import pytest
from backend.database.repository import repository
from backend.pipeline.configuration_manager import configuration_manager
from backend.pipeline.scenario_manager import scenario_manager
from backend.pipeline.scoring import performance_scorer
from backend.pipeline.comparison_engine import comparison_engine
from backend.pipeline.execution_engine import execution_engine
from backend.pipeline.integrated_pipeline import integrated_pipeline
from backend.api.routes import (
    get_pipeline_presets,
    get_pipeline_status,
    get_pipeline_results,
    get_pipeline_comparison,
    get_pipeline_summary,
    run_integrated_pipeline,
    run_individual_scenario,
    retry_pipeline_scenario
)

def test_six_scenarios_configurations_and_budgets():
    """Verify 3 distinct budget configurations with calculated costs and distinct specs."""
    configs = configuration_manager.get_budget_configurations()

    assert "low_budget" in configs
    assert "medium_budget" in configs
    assert "high_budget" in configs

    low = configs["low_budget"]
    med = configs["medium_budget"]
    high = configs["high_budget"]

    # Monotonic cost ordering
    assert low["total_cost"] < med["total_cost"] < high["total_cost"]
    assert low["target_budget"] <= 10000.0
    assert med["target_budget"] <= 25000.0
    assert high["target_budget"] <= 60000.0

    # Specific hardware differentiation
    assert low["battery_capacity_wh"] < med["battery_capacity_wh"] < high["battery_capacity_wh"]
    assert low["max_speed_mps"] < med["max_speed_mps"] < high["max_speed_mps"]
    assert low["payload_capacity_kg"] < med["payload_capacity_kg"] < high["payload_capacity_kg"]
    assert low["sensor_range_m"] < med["sensor_range_m"] < high["sensor_range_m"]

    # Components and datasheets exist
    for key, cfg in configs.items():
        assert len(cfg["components"]) >= 6
        for c in cfg["components"]:
            assert hasattr(c, "price")
            assert c.price > 0
            assert hasattr(c, "datasheet_url")

def test_scenario_execution_engine_features_integration():
    """Verify an individual scenario execution properly integrates Features 1-5."""
    res = execution_engine.execute_scenario(
        scenario_id="agri_high",
        env_id="agricultural_field",
        config_id="high_budget",
        start_coord=(2, 2),
        goal_coord=(26, 16)
    )

    assert res["status"] == "COMPLETED"
    assert res["environment_id"] == "agricultural_field"
    assert res["config_id"] == "high_budget"

    # Feature 1: Validation
    assert "validation" in res
    assert "component_validation" in res["validation"]
    assert "input_validation" in res["validation"]
    assert "output_validation" in res["validation"]

    # Feature 2: Block Diagram
    assert "block_diagram_summary" in res
    assert res["block_diagram_summary"]["total_nodes"] > 0
    assert len(res["block_diagram_summary"]["subsystems"]) >= 3

    # Feature 3: Datasheets
    assert res["datasheets_count"] >= 10

    # Feature 4: Pathfinding & coordinates
    assert len(res["planned_path"]) > 0
    assert res["start_coord"] == [2, 2]
    assert res["goal_coord"] == [26, 16]

    # Feature 5: ML predictions
    assert "ml_prediction" in res
    ml = res["ml_prediction"]
    assert "predicted_energy_efficiency_pct" in ml
    assert "predicted_pathfinding_success" in ml
    assert "winning_regressor" in ml
    assert "winning_classifier" in ml

    # All 4 Metrics categories
    metrics = res["metrics"]
    assert "navigation" in metrics
    assert "energy" in metrics
    assert "robot" in metrics
    assert "financial" in metrics

    assert metrics["navigation"]["actual_distance_m"] > 0
    assert metrics["energy"]["energy_consumed_wh"] > 0
    assert metrics["financial"]["total_robot_cost_inr"] > 0

def test_all_six_scenarios_pipeline_execution():
    """Verify execution of the full 2 Environments x 3 Budgets = 6 Scenarios pipeline."""
    run_res = scenario_manager.run_all(
        agri_start=(2, 2),
        agri_goal=(26, 16),
        hosp_start=(2, 2),
        hosp_goal=(22, 10)
    )

    assert run_res["pipeline_status"] in ["COMPLETED", "PARTIALLY_COMPLETED"]
    assert len(run_res["scenarios"]) == 6

    # Verify each scenario has unique ID and proper environment mapping
    scenario_ids = [s["scenario_id"] for s in run_res["scenarios"]]
    assert set(scenario_ids) == {"agri_low", "agri_medium", "agri_high", "hosp_low", "hosp_medium", "hosp_high"}

    # Three in Agriculture, three in Hospital
    agri_count = sum(1 for s in run_res["scenarios"] if s["environment_id"] == "agricultural_field")
    hosp_count = sum(1 for s in run_res["scenarios"] if s["environment_id"] == "hospital")
    assert agri_count == 3
    assert hosp_count == 3

    # Check that performance scores are calculated for all 6
    for s in run_res["scenarios"]:
        assert "overall_score" in s
        assert 0.0 <= s["overall_score"] <= 100.0
        assert "scores" in s
        assert "weights_applied" in s["scores"]

def test_performance_scoring_methodology_and_leaders():
    """Verify transparent weighted scoring with normalization and winner identification."""
    scenarios = scenario_manager.get_results()["scenarios"]
    assert len(scenarios) == 6

    # Verify custom weights configuration
    scorer = performance_scorer
    assert sum(scorer.weights.values()) == pytest.approx(1.0, 0.01)
    assert scorer.weights["navigation_efficiency"] == 0.25
    assert scorer.weights["energy_efficiency"] == 0.25
    assert scorer.weights["mission_success"] == 0.25
    assert scorer.weights["obstacle_avoidance"] == 0.15
    assert scorer.weights["cost_efficiency"] == 0.10

    leaders = scorer.evaluate_leaders(scenarios)
    assert "best_overall_scenario" in leaders
    assert "most_cost_effective_scenario" in leaders
    assert "most_energy_efficient_scenario" in leaders
    assert "best_performing_environment" in leaders
    assert "best_performing_budget_configuration" in leaders

def test_comparative_analytics_environments_and_budgets():
    """Verify comparative metrics across environments, budget tiers, and ML predictions."""
    scenarios = scenario_manager.get_results()["scenarios"]

    # 1. Environment Comparison
    env_comp = comparison_engine.compare_environments(scenarios)
    assert "agriculture" in env_comp
    assert "hospital" in env_comp
    assert env_comp["agriculture"]["scenarios_count"] == 3
    assert env_comp["hospital"]["scenarios_count"] == 3
    assert env_comp["agriculture"]["avg_energy_consumed_wh"] > 0
    assert env_comp["hospital"]["avg_energy_consumed_wh"] > 0

    # 2. Budget Comparison
    budget_comp = comparison_engine.compare_budgets(scenarios)
    assert len(budget_comp["tiers"]) == 3
    for tier in budget_comp["tiers"]:
        assert "config_id" in tier
        assert "cost_to_performance_ratio" in tier

    # 3. ML Prediction Comparison
    ml_comp = comparison_engine.compare_ml_predictions(scenarios)
    assert "scenario_comparisons" in ml_comp
    assert len(ml_comp["scenario_comparisons"]) == 6
    assert "overall_energy_prediction_mae" in ml_comp
    assert "overall_classification_accuracy_pct" in ml_comp

def test_scenario_isolation_and_retry():
    """Verify individual scenario execution and retry mechanism."""
    # Run a single scenario
    single_res = scenario_manager.run_single("hosp_medium", start_coord=(2, 2), goal_coord=(10, 4))
    assert single_res["scenario_id"] == "hosp_medium"
    assert single_res["status"] == "COMPLETED"
    assert single_res["start_coord"] == [2, 2]
    assert single_res["goal_coord"] == [10, 4]

    # Retry the scenario
    retry_res = scenario_manager.retry_scenario("hosp_medium")
    assert retry_res["scenario_id"] == "hosp_medium"
    assert retry_res["status"] == "COMPLETED"

def test_api_pipeline_endpoints():
    """Verify API pipeline endpoints return correct payloads."""
    presets = get_pipeline_presets()
    assert "environments" in presets
    assert "configurations" in presets

    status = get_pipeline_status()
    assert status["total_scenarios"] == 6
    assert "progress_pct" in status
    assert "statuses" in status

    results = get_pipeline_results()
    assert "scenarios" in results
    assert "leaders" in results
    assert "comparisons" in results

    comparison = get_pipeline_comparison()
    assert "environment_comparison" in comparison
    assert "budget_comparison" in comparison
    assert "ml_prediction_comparison" in comparison

    summary = get_pipeline_summary()
    assert "leaders" in summary
    assert "pipeline_status" in summary

    # Single scenario run via API route
    single = run_individual_scenario("agri_low", payload={"start": [2, 2], "goal": [8, 6]})
    assert single["scenario_id"] == "agri_low"
    assert single["status"] == "COMPLETED"

    # Retry via API route
    retry = retry_pipeline_scenario("agri_low")
    assert retry["scenario_id"] == "agri_low"
