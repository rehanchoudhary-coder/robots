from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query
from backend.database.repository import repository
from backend.models.schemas import (
    ComponentItem,
    EnvironmentItem,
    RobotRequirementsInput,
    RecommendationResponse,
    CustomEnvironmentInput,
    SimulationRequest,
    SimulationResult,
    LLMExplanationRequest,
    LLMExplanationResponse,
    ComparisonRequest,
    ComparisonResult
)
from backend.recommendation.engine import recommendation_engine
from backend.environment.generator import environment_generator
from backend.simulation.engine import simulation_engine
from backend.llm.explainer import llm_explainer
from backend.analytics.comparison import comparison_engine
from backend.validation.validator import validator
from backend.analytics.diagram import block_diagram_generator
from backend.ml.evaluation import ml_evaluator
from backend.pipeline.integrated_pipeline import integrated_pipeline
from backend.pipeline.scenario_manager import scenario_manager
from backend.pipeline.configuration_manager import configuration_manager
from backend.datasheet.service import datasheet_service
import os
from backend.datasheet.service import datasheet_service

router = APIRouter()

@router.get("/health")
def health_check():
    return {"status": "online", "system": "Budget Based Robot Simulator Using ML API", "version": "3.0.0"}

# ── Component Database Routes ────────────────────────────────────────────────

@router.get("/components", response_model=List[ComponentItem])
def list_components(category: str = None):
    if category:
        return repository.get_components_by_category(category)
    return repository.get_all_components()

@router.get("/components/{comp_id}", response_model=ComponentItem)
def get_component(comp_id: str):
    comp = repository.get_component_by_id(comp_id)
    if not comp:
        raise HTTPException(status_code=404, detail=f"Component '{comp_id}' not found.")
    return comp

@router.post("/components", response_model=ComponentItem)
def create_component(comp: ComponentItem):
    return repository.add_component(comp)

# ── Environment Database Routes ──────────────────────────────────────────────

@router.get("/environments", response_model=List[EnvironmentItem])
def list_environments():
    return repository.get_all_environments()

@router.get("/environments/{env_id}", response_model=EnvironmentItem)
def get_environment(env_id: str):
    env = repository.get_environment_by_id(env_id)
    if not env:
        raise HTTPException(status_code=404, detail=f"Environment '{env_id}' not found.")
    return env

@router.post("/environments", response_model=EnvironmentItem)
def create_environment(env: EnvironmentItem):
    return repository.add_environment(env)

@router.post("/environment/custom", response_model=EnvironmentItem)
def generate_custom_environment(input_data: CustomEnvironmentInput):
    return environment_generator.generate_custom_environment(input_data)

# ── Recommendation & Simulation Routes ───────────────────────────────────────

from fastapi.responses import Response, FileResponse
from backend.webots.manager import webots_manager

@router.post("/recommend", response_model=RecommendationResponse)
def recommend_robot(req: RobotRequirementsInput):
    return recommendation_engine.recommend(req)

@router.post("/simulate", response_model=SimulationResult)
def run_simulation(req: SimulationRequest):
    return simulation_engine.run_simulation(req)

@router.post("/simulation/rate-telemetry")
def rate_telemetry(payload: dict):
    """Calculates live dynamic performance score from real-time simulation metrics."""
    return simulation_engine.calculate_live_performance_score(
        distance_travelled_m=payload.get("distance_travelled_m", 0.0),
        duration_seconds=payload.get("duration_seconds", 0.0),
        goal_distance_remaining_m=payload.get("goal_distance_remaining_m", 1.0),
        initial_goal_distance_m=payload.get("initial_goal_distance_m", 5.0),
        collisions_count=payload.get("collisions_count", 0),
        near_misses_count=payload.get("near_misses_count", 0),
        heading_changes_rad=payload.get("heading_changes_rad", 0.0),
        battery_consumed_pct=payload.get("battery_consumed_pct", 0.0),
        is_goal_reached=payload.get("is_goal_reached", False)
    )

@router.post("/explain-component", response_model=LLMExplanationResponse)

def explain_component(req: LLMExplanationRequest):
    return llm_explainer.explain_component(req)

@router.post("/compare", response_model=ComparisonResult)
def compare_robots(req: ComparisonRequest):
    return comparison_engine.compare_robots(req)

# ── Webots 3D Simulator Integration Routes ───────────────────────────────────

@router.get("/webots/status")
def get_webots_status():
    """Returns Webots installation check, detected binary path, and active execution mode."""
    return webots_manager.get_status()

@router.post("/webots/generate-world")
def generate_webots_world(payload: dict):
    """Dynamically generates a Webots .wbt world file tailored for the robot BOM and environment."""
    env_id = payload.get("environment_id", "warehouse")
    components = payload.get("components", [])
    world_text = webots_manager.generate_custom_world(env_id, components)
    return {"status": "success", "world_definition": world_text}

@router.get("/webots/download-project")
def download_webots_project():
    """Packages and downloads the complete Webots project (.wbt, .proto, controllers) as a zip file."""
    zip_bytes = webots_manager.export_project_zip()
    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=budget_robot_webots_project.zip"}
    )

# ── Requirement 1: Validation Engine Routes ──────────────────────────────────

@router.post("/validate/components")
def validate_components(payload: dict):
    """Validates component configuration for electrical, physical, and budget compliance."""
    raw_comps = payload.get("components", [])
    comps = [ComponentItem(**c) if isinstance(c, dict) else c for c in raw_comps]
    budget = float(payload.get("budget", 20000.0))
    purpose = payload.get("purpose", "Inspection Rover")
    payload_kg = float(payload.get("payload_kg", 2.0))
    return validator.validate_component_configuration(comps, budget, purpose, payload_kg)

@router.post("/validate/simulation")
def validate_simulation(payload: dict):
    """Validates simulation telemetry results against theoretical and environmental constraints."""
    sim_result = payload.get("simulation_result", {})
    env_data = payload.get("environment")
    env = EnvironmentItem(**env_data) if env_data else None
    return validator.validate_simulation_result(sim_result, env)

@router.post("/validate/simulation-input")
def validate_simulation_inputs(payload: dict):
    """Validates simulation inputs (components, environment, waypoints, tasks) before execution."""
    return validator.validate_simulation_input(payload)

# ── Requirement 2: Robot Block Diagram Routes ────────────────────────────────

@router.post("/analytics/diagram")
def generate_block_diagram(payload: dict):
    """Generates hardware subsystem nodes and directed power/signal flow edges."""
    raw_comps = payload.get("components", [])
    comps = [ComponentItem(**c) if isinstance(c, dict) else c for c in raw_comps]
    return block_diagram_generator.generate_diagram(comps)

# ── Requirement 3: Technical Datasheet References Routes ─────────────────────

def build_datasheet_record(c: ComponentItem) -> dict:
    has_url = bool(c.datasheet_url and c.datasheet_url.strip())
    is_pdf = has_url and c.datasheet_url.lower().endswith('.pdf')
    is_verified = bool(c.datasheet_verified and has_url)
    
    doc_type = "Official Manufacturer Datasheet (PDF)" if is_pdf else ("Official Product Documentation" if has_url else "Datasheet not available")
    
    # Calculate approximate operating current in mA (P = V * I -> I = P / V)
    current_ma = None
    if c.power_consumption_mw and c.voltage:
        import re
        v_match = re.search(r"(\d+(\.\d+)?)", c.voltage)
        if v_match:
            try:
                v_val = float(v_match.group(1))
                if v_val > 0:
                    current_ma = round(c.power_consumption_mw / v_val, 1)
            except Exception:
                pass

    return {
        "id": c.id,
        "name": c.name,
        "category": c.category,
        "manufacturer": c.manufacturer or "Standard Robotics",
        "part_number": c.part_number or c.id.upper(),
        "datasheet_url": c.datasheet_url or "",
        "datasheet_verified": is_verified,
        "datasheet_status": "VERIFIED" if is_verified else "UNAVAILABLE",
        "documentation_type": doc_type,
        "key_datasheet_parameters": c.key_datasheet_parameters or {},
        "voltage": c.voltage,
        "power_consumption_mw": c.power_consumption_mw,
        "estimated_current_ma": current_ma,
        "weight_g": c.weight_g,
        "specs": c.specs or {},
        "description": c.description
    }

@router.get("/datasheets")
def list_datasheet_references():
    """Returns official technical datasheet references for all components in database."""
    components = repository.get_all_components()
    return [build_datasheet_record(c) for c in components]

@router.get("/datasheets/{comp_id}")
def get_datasheet_reference(comp_id: str):
    """Returns technical datasheet reference for a specific component."""
    c = repository.get_component_by_id(comp_id)
    if not c:
        raise HTTPException(status_code=404, detail=f"Component '{comp_id}' not found in database.")
    return build_datasheet_record(c)

@router.post("/datasheets/configuration")
def get_configuration_datasheets(payload: dict):
    """Returns technical datasheet references for components in a selected robot configuration."""
    raw_comps = payload.get("components", []) or payload.get("component_ids", [])
    results = []
    for item in raw_comps:
        comp_id = item if isinstance(item, str) else item.get("id")
        if comp_id:
            c = repository.get_component_by_id(comp_id)
            if c:
                results.append(build_datasheet_record(c))
            else:
                results.append({
                    "id": comp_id,
                    "name": comp_id,
                    "category": "unknown",
                    "manufacturer": "Unknown",
                    "part_number": comp_id.upper(),
                    "datasheet_url": "",
                    "datasheet_verified": False,
                    "datasheet_status": "NOT_FOUND",
                    "documentation_type": "Datasheet not available",
                    "message": f"Component ID '{comp_id}' not found in database."
                })
    return results

# ── Requirement 4: Environment Waypoints Routes ──────────────────────────────

@router.get("/environments/{env_id}/waypoints")
def get_environment_waypoints(env_id: str):
    """Returns available navigation waypoints, map dimensions, and obstacles for the given environment."""
    env = repository.get_environment_by_id(env_id)
    if not env:
        raise HTTPException(status_code=404, detail=f"Environment '{env_id}' not found.")
    from backend.simulation.pathfinder import get_environment_obstacles
    obs = [{"x": pt[0], "y": pt[1]} for pt in sorted(get_environment_obstacles(env))]
    return {
        "environment_id": env.id,
        "environment_name": env.name,
        "map_dimensions": {"width": 30, "height": 20},
        "obstacles": obs,
        "waypoints": env.predefined_waypoints or []
    }

# ── Requirement 5: Machine Learning Evaluation Routes ────────────────────────

@router.get("/ml/evaluation")
def get_ml_model_evaluation(force_retrain: bool = False):
    """
    Evaluates multiple ML classification models (Pathfinding Success) and
    regression models (Energy Efficiency) on the real project dataset.
    Automatically identifies and persists the best-performing models.
    """
    return ml_evaluator.evaluate_models(force_retrain=force_retrain)

@router.post("/ml/retrain")
def retrain_and_select_best_models():
    """
    Forces retraining across all 14 candidate models, performs scientific validation comparison,
    automatically selects the winning models, evaluates on untouched test data, and persists them.
    """
    return ml_evaluator.evaluate_models(force_retrain=True)

@router.post("/ml/predict")
def predict_with_best_models(payload: Optional[dict] = None):
    """
    Generates real-time predictions for robotics simulation telemetry using the
    automatically selected best-performing ML models.
    """
    p = payload or {}
    return ml_evaluator.predict_with_best_models(p)

# ── Requirement 6: Integrated End-to-End Pipeline Routes ─────────────────────

@router.get("/pipeline/presets")
def get_pipeline_presets():
    """Returns the 3 budget configurations and 2 environments for experimental comparison."""
    configs = integrated_pipeline.get_preset_configurations()
    env_agri = repository.get_environment_by_id("agricultural_field")
    env_hosp = repository.get_environment_by_id("hospital")
    return {
        "environments": {
            "agriculture": env_agri.model_dump() if env_agri else None,
            "hospital": env_hosp.model_dump() if env_hosp else None
        },
        "configurations": {
            k: {
                "id": v["id"],
                "tier": v["tier"],
                "target_budget": v["target_budget"],
                "total_cost": v["total_cost"],
                "description": v["description"],
                "components_count": len(v["components"]),
                "components": [c.model_dump() for c in v["components"]],
                "battery_capacity_wh": v.get("battery_capacity_wh", 30.0),
                "max_speed_mps": v.get("max_speed_mps", 0.5),
                "payload_capacity_kg": v.get("payload_capacity_kg", 2.5),
                "sensor_range_m": v.get("sensor_range_m", 5.0)
            }
            for k, v in configs.items()
        }
    }

@router.get("/pipeline/status")
def get_pipeline_status():
    """Returns the current execution status and progress across all 6 scenarios."""
    return scenario_manager.get_status()

@router.get("/pipeline/results")
def get_pipeline_results():
    """Returns the full evaluation results for all 6 scenarios."""
    return scenario_manager.get_results()

@router.get("/pipeline/comparison")
def get_pipeline_comparison():
    """Returns environment-to-environment and budget-to-budget comparative analysis."""
    results = scenario_manager.get_results()
    return results.get("comparisons", {})

@router.get("/pipeline/summary")
def get_pipeline_summary():
    """Returns performance summary, leaders, and strategic recommendations."""
    results = scenario_manager.get_results()
    return {
        "pipeline_status": results.get("pipeline_status"),
        "total_execution_time_s": results.get("total_execution_time_s"),
        "scenarios_count": results.get("scenarios_count", len(results.get("scenarios", []))),
        "leaders": results.get("leaders", {}),
        "recommendations": results.get("recommendations", {})
    }

@router.post("/pipeline/run")
def run_integrated_pipeline(payload: Optional[dict] = None):
    """
    Executes the end-to-end experimental pipeline:
    2 Environments x 3 Budget Configurations matrix with validation, block diagrams,
    datasheet references, pathfinding, simulation, ML models, and final recommendation.
    """
    p = payload or {}
    agri_start = tuple(p.get("agri_start", [2, 2]))
    agri_goal = tuple(p.get("agri_goal", [26, 16]))
    hosp_start = tuple(p.get("hosp_start", [2, 2]))
    hosp_goal = tuple(p.get("hosp_goal", [22, 10]))

    return integrated_pipeline.run_pipeline(
        agri_start=agri_start,
        agri_goal=agri_goal,
        hosp_start=hosp_start,
        hosp_goal=hosp_goal
    )

@router.post("/pipeline/run/{scenario_id}")
def run_individual_scenario(scenario_id: str, payload: Optional[dict] = None):
    """Executes a single scenario by its ID with full isolation."""
    p = payload or {}
    start = tuple(p["start"]) if "start" in p else None
    goal = tuple(p["goal"]) if "goal" in p else None
    try:
        return scenario_manager.run_single(scenario_id, start_coord=start, goal_coord=goal)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/pipeline/retry/{scenario_id}")
def retry_pipeline_scenario(scenario_id: str):
    """Retries a specific scenario."""
    try:
        return scenario_manager.retry_scenario(scenario_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))



# ==== Datasheet Endpoints ====
@router.get("/datasheet/{comp_id}/view")
def view_datasheet(comp_id: str):
    """Serve the PDF datasheet for a component inline (browser view)."""
    pdf_path = datasheet_service.get_pdf_path(comp_id)
    if not pdf_path:
        raise HTTPException(status_code=404, detail=f"Datasheet PDF for component '{comp_id}' not found.")
    return FileResponse(pdf_path, media_type="application/pdf")

@router.get("/datasheet/{comp_id}/download")
def download_datasheet(comp_id: str):
    """Force download of the component's datasheet PDF."""
    pdf_path = datasheet_service.get_pdf_path(comp_id)
    if not pdf_path:
        raise HTTPException(status_code=404, detail=f"Datasheet PDF for component '{comp_id}' not found.")
    filename = os.path.basename(pdf_path)
    return FileResponse(pdf_path, media_type="application/pdf", filename=filename)

@router.get("/datasheet/audit")
def audit_datasheets():
    """Return summary of datasheet coverage and verification status."""
    return datasheet_service.audit_catalog()
