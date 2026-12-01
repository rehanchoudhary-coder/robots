import pytest
from backend.database.repository import repository
from backend.models.schemas import (
    ComponentItem,
    EnvironmentItem,
    RobotRequirementsInput,
    SimulationRequest
)
from backend.validation.validator import validator
from backend.analytics.diagram import block_diagram_generator
from backend.simulation.pathfinder import pathfinder
from backend.ml.evaluation import ml_evaluator
from backend.pipeline.integrated_pipeline import integrated_pipeline
from backend.recommendation.engine import recommendation_engine
from backend.simulation.engine import simulation_engine

def test_req1_component_and_simulation_validation():
    """Requirement 1: Component and Simulation Validation."""
    all_comps = repository.get_all_components()
    subset = all_comps[:6]

    # 1. Component validation
    val_res = validator.validate_component_configuration(
        components=subset,
        budget=20000.0,
        purpose="Patrol Rover",
        payload_kg=2.0
    )
    assert val_res["status"] in ["PASSED", "WARNING", "FAILED"]
    assert "checks" in val_res
    assert len(val_res["checks"]) >= 5
    assert "summary" in val_res

    # Test invalid component check
    bad_comp = ComponentItem(
        id="bad-mcu",
        name="Defective MCU",
        category="microcontroller",
        price=-100.0,  # invalid price
        voltage="",    # missing voltage
        power_consumption_mw=-50.0,  # invalid power
        performance_rating=3.0,
        specs={},
        description="Bad component",
        weight_g=-10.0  # invalid weight
    )
    val_bad = validator.validate_component_configuration([bad_comp], budget=1000.0)
    assert val_bad["status"] == "FAILED"
    assert val_bad["failed_checks"] > 0
    assert len(val_bad["errors"]) > 0

    # 2. Simulation result validation
    sim_dict = {
        "distance_travelled_m": 25.0,
        "battery_consumed_pct": 12.0,
        "obstacles_encountered": 10,
        "obstacles_avoided": 9,
        "task_completion_rate_pct": 92.0,
        "navigation_success_rate_pct": 90.0,
        "overall_performance_score": 88.0
    }
    env = repository.get_environment_by_id("warehouse")
    val_sim = validator.validate_simulation_result(sim_dict, env)
    assert val_sim["status"] in ["PASSED", "WARNING"]
    assert len(val_sim["checks"]) >= 4

    # Test invalid simulation result (e.g. avoided > encountered)
    sim_bad = {
        "distance_travelled_m": 25.0,
        "battery_consumed_pct": 120.0,  # out of bounds > 100%
        "obstacles_encountered": 5,
        "obstacles_avoided": 8,  # avoided > encountered
        "task_completion_rate_pct": 150.0,
        "navigation_success_rate_pct": 90.0,
        "overall_performance_score": 88.0
    }
    val_sim_bad = validator.validate_simulation_result(sim_bad, env)
    assert val_sim_bad["status"] == "FAILED"
    assert val_sim_bad["failed_checks"] >= 1

def test_req2_robot_block_diagram():
    """Requirement 2: Functional Block Diagram for the Robot."""
    comps = repository.get_all_components()[:8]
    diagram = block_diagram_generator.generate_diagram(comps)

    assert "nodes" in diagram
    assert "edges" in diagram
    assert "subsystems" in diagram
    assert diagram["total_nodes"] > 0
    assert diagram["total_edges"] > 0

    # Verify key subsystems
    subsystems = diagram["subsystems"]
    assert any(k in subsystems for k in ["power", "control", "sensors", "actuators", "chassis"])

    # Verify edges have source, target, type, and label
    for edge in diagram["edges"]:
        assert "source" in edge
        assert "target" in edge
        assert "type" in edge
        assert "label" in edge

def test_req3_datasheet_references():
    """Requirement 3: References from Component Standard Datasheets."""
    components = repository.get_all_components()
    assert len(components) > 20

    # Check that components have manufacturer, part number, and datasheet metadata
    for c in components:
        assert hasattr(c, "manufacturer")
        assert hasattr(c, "part_number")
        assert hasattr(c, "datasheet_url")
        assert hasattr(c, "key_datasheet_parameters")

    # Specific check for industry-standard parts
    esp32 = repository.get_component_by_id("esp32-s3")
    assert esp32 is not None
    assert esp32.manufacturer == "Espressif Systems"
    assert "ESP32" in esp32.part_number
    assert "espressif.com" in esp32.datasheet_url
    assert esp32.datasheet_verified is True
    assert any("Operating" in k and "Temp" in k for k in esp32.key_datasheet_parameters)

    rplidar = repository.get_component_by_id("rplidar-a1")
    assert rplidar is not None
    assert rplidar.manufacturer == "Slamtec"
    assert "slamtec.com" in rplidar.datasheet_url

def test_req4_environment_based_start_and_end_point_selection():
    """Requirement 4: Environment-Based Start and End Point Selection."""
    env_agri = repository.get_environment_by_id("agricultural_field")
    env_hosp = repository.get_environment_by_id("hospital")

    assert env_agri is not None
    assert env_hosp is not None
    assert len(env_agri.predefined_waypoints) >= 3
    assert len(env_hosp.predefined_waypoints) >= 3

    # Waypoints have unique IDs, names, and (x, y) coordinates
    for wp in env_agri.predefined_waypoints:
        assert "id" in wp
        assert "name" in wp
        assert "x" in wp
        assert "y" in wp

    # A* Pathfinding between selected start and end points
    start = (env_agri.predefined_waypoints[0]["x"], env_agri.predefined_waypoints[0]["y"])
    goal = (env_agri.predefined_waypoints[-1]["x"], env_agri.predefined_waypoints[-1]["y"])

    obstacles = {(8, 6), (12, 10), (16, 12)}
    path_res = pathfinder.find_path(start, goal, obstacles)

    assert path_res["status"] == "SUCCESS"
    assert path_res["path_length_m"] > 0
    assert len(path_res["path"]) >= 2
    assert path_res["path"][0] == start
    assert path_res["path"][-1] == goal

def test_req5_ml_model_evaluation():
    """Requirement 5: Test Different ML Models on Dataset and Evaluate Them."""
    eval_res = ml_evaluator.evaluate_models()

    assert "dataset_info" in eval_res
    assert "classification" in eval_res
    assert "regression" in eval_res

    # Check Classification task (Pathfinding Success)
    cls_task = eval_res["classification"]
    assert cls_task["task_type"] == "Binary Classification"
    assert "best_model" in cls_task
    assert len(cls_task["models"]) >= 3
    for m in cls_task["models"]:
        assert "accuracy_pct" in m
        assert "precision_pct" in m
        assert "recall_pct" in m
        assert "f1_score" in m

    # Check Regression task (Energy Efficiency %)
    reg_task = eval_res["regression"]
    assert reg_task["task_type"] == "Continuous Regression"
    assert "best_model" in reg_task
    assert len(reg_task["models"]) >= 3
    for m in reg_task["models"]:
        assert "mae" in m
        assert "mse" in m
        assert "rmse" in m
        assert "r2_score" in m

def test_req6_two_environments_three_budget_configs_pipeline():
    """Requirement 6: Two Environments + Three Budget Robot Configurations + Pipeline Creation."""
    configs = integrated_pipeline.get_preset_configurations()

    # 3 distinct budget configurations
    assert "low_budget" in configs
    assert "medium_budget" in configs
    assert "high_budget" in configs

    assert configs["low_budget"]["total_cost"] < configs["medium_budget"]["total_cost"]
    assert configs["medium_budget"]["total_cost"] < configs["high_budget"]["total_cost"]

    # Execute Integrated Pipeline
    pipeline_result = integrated_pipeline.run_pipeline(
        agri_start=(2, 2),
        agri_goal=(26, 16),
        hosp_start=(2, 2),
        hosp_goal=(22, 10)
    )

    assert pipeline_result["pipeline_status"] == "COMPLETED"
    assert "environments" in pipeline_result
    assert "agriculture" in pipeline_result["environments"]
    assert "hospital" in pipeline_result["environments"]

    # Experimental matrix of 6 scenarios (3 configs x 2 environments)
    matrix = pipeline_result["experimental_matrix"]
    assert len(matrix) == 6

    # Verify recommendations derived from scenario performance
    recs = pipeline_result["recommendations"]
    assert "agriculture_optimal" in recs
    assert "hospital_optimal" in recs
    assert recs["agriculture_optimal"] in ["low_budget", "medium_budget", "high_budget"]
    assert recs["hospital_optimal"] in ["low_budget", "medium_budget", "high_budget"]
    assert recs["agriculture_score"] is not None
    assert recs["hospital_score"] is not None
