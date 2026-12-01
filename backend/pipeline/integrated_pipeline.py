import os
from typing import Dict, Any, List, Optional, Tuple
from backend.database.repository import repository
from backend.models.schemas import ComponentItem, EnvironmentItem, SimulationRequest
from backend.validation.validator import validator
from backend.analytics.diagram import block_diagram_generator
from backend.simulation.engine import simulation_engine
from backend.simulation.pathfinder import pathfinder, get_environment_obstacles
from backend.ml.evaluation import ml_evaluator
from backend.pipeline.configuration_manager import configuration_manager
from backend.pipeline.scenario_manager import scenario_manager
from backend.pipeline.scoring import performance_scorer
from backend.pipeline.comparison_engine import comparison_engine

class IntegratedPipelineEngine:
    """
    End-to-End Integrated Robotics Evaluation Pipeline (Feature 6).
    Evaluates 3 distinct Budget Configurations (Low, Medium, High) across
    2 Environments (Agriculture vs Hospital) connecting validation, block diagrams,
    datasheets, physics simulation, pathfinding, and ML models.
    """

    def get_preset_configurations(self) -> Dict[str, Dict[str, Any]]:
        return configuration_manager.get_budget_configurations()

    def run_pipeline(
        self,
        agri_start: Tuple[int, int] = (2, 2),
        agri_goal: Tuple[int, int] = (26, 16),
        hosp_start: Tuple[int, int] = (2, 2),
        hosp_goal: Tuple[int, int] = (22, 10)
    ) -> Dict[str, Any]:
        """
        Executes the full 2-Environment x 3-Budget Robot experimental matrix
        with component validation, block diagram generation, datasheet references,
        A* pathfinding, physics simulation, ML model predictions, and performance scoring.
        """
        # Execute the 6 scenarios through the centralized scenario manager
        run_data = scenario_manager.run_all(
            agri_start=agri_start,
            agri_goal=agri_goal,
            hosp_start=hosp_start,
            hosp_goal=hosp_goal
        )

        env_agri = repository.get_environment_by_id("agricultural_field")
        env_hosp = repository.get_environment_by_id("hospital")

        if not env_agri or not env_hosp:
            raise ValueError("Required environments 'agricultural_field' or 'hospital' not found in database.")

        configs = configuration_manager.get_budget_configurations()

        # Build configurations analysis for legacy and block diagram compatibility
        configurations_analysis = {}
        for cfg_key, cfg in configs.items():
            comps = cfg["components"]
            comp_val = validator.validate_component_configuration(
                components=comps,
                budget=cfg["target_budget"],
                purpose="Autonomous Field & Facility Navigation",
                payload_kg=cfg.get("payload_capacity_kg", 2.5)
            )
            diagram = block_diagram_generator.generate_diagram(comps)
            datasheets = [
                {
                    "component_id": c.id,
                    "name": c.name,
                    "category": c.category,
                    "manufacturer": getattr(c, "manufacturer", "Standard"),
                    "part_number": getattr(c, "part_number", c.id.upper()),
                    "datasheet_url": getattr(c, "datasheet_url", ""),
                    "verified": getattr(c, "datasheet_verified", True),
                    "key_parameters": getattr(c, "key_datasheet_parameters", {})
                }
                for c in comps
            ]

            configurations_analysis[cfg_key] = {
                "config_id": cfg_key,
                "tier": cfg["tier"],
                "total_cost": cfg["total_cost"],
                "target_budget": cfg["target_budget"],
                "components_count": len(comps),
                "validation": comp_val,
                "block_diagram": diagram,
                "datasheet_references": datasheets,
                "suitability_agriculture": cfg.get("suitability_agriculture", 60.0),
                "suitability_hospital": cfg.get("suitability_hospital", 75.0)
            }

        # Build legacy experimental_matrix rows from the 6 scenarios
        experiments = []
        for s in run_data["scenarios"]:
            m = s["metrics"]
            experiments.append({
                "experiment_id": s["scenario_id"],
                "scenario_id": s["scenario_id"],
                "config_id": s["config_id"],
                "config_name": s["config_name"],
                "environment_id": s["environment_id"],
                "environment_name": s["environment_name"],
                "cost": m["financial"]["total_robot_cost_inr"],
                "distance_m": m["navigation"]["actual_distance_m"],
                "obstacles_avoided_pct": m["robot"]["obstacle_avoidance_rate_pct"],
                "battery_consumed_pct": m["energy"]["battery_consumed_pct"],
                "runtime_mins": round(m["navigation"]["completion_time_s"] / 60.0, 1),
                "task_completion_pct": m["robot"]["task_completion_rate_pct"],
                "overall_score": s.get("overall_score", 85.0),
                "validation_status": s["validation"]["overall_validation_status"],
                "suitability_score": configurations_analysis.get(s["config_id"], {}).get(
                    "suitability_agriculture" if s["environment_id"] == "agricultural_field" else "suitability_hospital",
                    80.0
                )
            })

        # Machine Learning Multi-Model Evaluation
        ml_benchmarks = ml_evaluator.evaluate_models()

        # Dynamically determine winners from actual evaluated scenario scores
        agri_scenarios = [s for s in run_data["scenarios"] if s["environment_id"] == "agricultural_field"]
        hosp_scenarios = [s for s in run_data["scenarios"] if s["environment_id"] == "hospital"]

        agri_winner = max(agri_scenarios, key=lambda s: s.get("overall_score", 0.0)) if agri_scenarios else run_data["scenarios"][0]
        hosp_winner = max(hosp_scenarios, key=lambda s: s.get("overall_score", 0.0)) if hosp_scenarios else run_data["scenarios"][0]
        overall_winner = max(run_data["scenarios"], key=lambda s: s.get("overall_score", 0.0))

        # Strategic Final Recommendations derived genuinely from evaluated data
        recommendation_agriculture = (
            f"Recommended for Agriculture: {agri_winner['config_name']} (Score: {agri_winner.get('overall_score')}/100). "
            f"Technical Justification: Under standardized multi-criteria evaluation, {agri_winner['config_name']} achieved the highest composite score "
            f"({agri_winner.get('overall_score')}/100) in the agricultural field, driven by superior energy efficiency ({agri_winner['metrics']['energy']['energy_consumed_wh']} Wh) "
            f"and cost efficiency (₹{agri_winner['metrics']['financial']['total_robot_cost_inr']:,.0f}), with a measured task completion rate of {agri_winner['metrics']['robot']['task_completion_rate_pct']}%."
        )

        recommendation_hospital = (
            f"Recommended for Hospital: {hosp_winner['config_name']} (Score: {hosp_winner.get('overall_score')}/100). "
            f"Technical Justification: For high-density clinical indoor transport, {hosp_winner['config_name']} secured the top environment score "
            f"({hosp_winner.get('overall_score')}/100), delivering {hosp_winner['metrics']['robot']['task_completion_rate_pct']}% task completion "
            f"and {hosp_winner['metrics']['robot']['obstacle_avoidance_rate_pct']}% obstacle avoidance rate."
        )

        # Retrieve paths for environment summaries
        path_agri = next((s["planned_path"] for s in run_data["scenarios"] if s["environment_id"] == "agricultural_field"), [])
        path_hosp = next((s["planned_path"] for s in run_data["scenarios"] if s["environment_id"] == "hospital"), [])
        dist_agri = next((s["metrics"]["navigation"]["planned_path_length_m"] for s in run_data["scenarios"] if s["environment_id"] == "agricultural_field"), 0.0)
        dist_hosp = next((s["metrics"]["navigation"]["planned_path_length_m"] for s in run_data["scenarios"] if s["environment_id"] == "hospital"), 0.0)

        return {
            "run_id": run_data["run_id"],
            "pipeline_status": run_data["pipeline_status"],
            "total_execution_time_s": run_data["total_execution_time_s"],
            "environments": {
                "agriculture": {
                    "info": env_agri.model_dump(),
                    "selected_start": list(agri_start),
                    "selected_goal": list(agri_goal),
                    "path_length_m": dist_agri,
                    "planned_path": path_agri
                },
                "hospital": {
                    "info": env_hosp.model_dump(),
                    "selected_start": list(hosp_start),
                    "selected_goal": list(hosp_goal),
                    "path_length_m": dist_hosp,
                    "planned_path": path_hosp
                }
            },
            "configurations": configurations_analysis,
            "experimental_matrix": experiments,
            "six_scenarios": run_data["scenarios"],
            "scenario_leaders": run_data["leaders"],
            "comparisons": run_data["comparisons"],
            "ml_evaluation": ml_benchmarks,
            "recommendations": {
                "agriculture_optimal": agri_winner["config_id"],
                "agriculture_config_name": agri_winner["config_name"],
                "agriculture_score": agri_winner.get("overall_score"),
                "agriculture_task_completion_pct": agri_winner["metrics"]["robot"]["task_completion_rate_pct"],
                "agriculture_summary": recommendation_agriculture,
                "hospital_optimal": hosp_winner["config_id"],
                "hospital_config_name": hosp_winner["config_name"],
                "hospital_score": hosp_winner.get("overall_score"),
                "hospital_task_completion_pct": hosp_winner["metrics"]["robot"]["task_completion_rate_pct"],
                "hospital_summary": recommendation_hospital,
                "overall_winner_scenario_id": overall_winner["scenario_id"],
                "overall_winner_score": overall_winner.get("overall_score"),
                "overall_winner_config_name": overall_winner["config_name"]
            }
        }

integrated_pipeline = IntegratedPipelineEngine()
