import pytest
from backend.database.repository import repository
from backend.models.schemas import ComponentItem, EnvironmentItem, SimulationRequest
from backend.validation.validator import validator
from backend.simulation.engine import simulation_engine
from backend.recommendation.engine import recommendation_engine
from backend.api.routes import (
    validate_components,
    validate_simulation,
    validate_simulation_inputs
)

def test_valid_component_configuration():
    """Verify that a complete, well-formed component stack passes validation."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    
    # Balanced 2WD rover with MCU, motor, driver, battery, chassis, sensor, and regulator
    valid_stack = [
        comp_map["arduino-uno-r3"],
        comp_map["dc-gearmotor-12v"],
        comp_map["l298n"],
        comp_map["lipo-3s"],
        comp_map["acrylic-2wd"],
        comp_map["hcsr04"],
        comp_map["lm2596"]
    ]
    
    report = validator.validate_component_configuration(
        components=valid_stack,
        budget=15000.0,
        purpose="Autonomous Obstacle Avoidance",
        payload_kg=1.0
    )
    
    assert report["status"] in ["PASSED", "WARNING"]
    assert report["failed_checks"] == 0
    assert len(report["errors"]) == 0
    assert report["total_checks"] >= 5
    assert any(c["name"] == "Essential Subsystem Completeness" and c["passed"] for c in report["checks"])
    assert any(c["name"] == "Voltage Compatibility & Regulation Check" and c["passed"] for c in report["checks"])
    assert any(c["name"] == "Budget Compliance Check" and c["passed"] for c in report["checks"])

def test_missing_component_parameters():
    """Verify that missing, negative, or blank parameters are caught with specific error messages."""
    defective_comp = ComponentItem(
        id="defective-part",
        name="Defective Sensor Part",
        category="sensors",
        price=-450.0,                 # Invalid negative price
        voltage="",                   # Blank voltage
        power_consumption_mw=-120.0,  # Negative power
        performance_rating=2.5,
        specs={},
        description="Defective part for unit testing",
        weight_g=0.0                  # Zero weight
    )
    
    report = validator.validate_component_configuration([defective_comp], budget=5000.0)
    assert report["status"] == "FAILED"
    assert report["failed_checks"] >= 1
    
    # Check that each defective field is reported
    error_str = " ".join(report["errors"])
    assert "price" in error_str.lower()
    assert "voltage" in error_str.lower()
    assert "power" in error_str.lower()
    assert "weight" in error_str.lower()
    assert "Defective Sensor Part" in error_str

def test_missing_essential_subsystems():
    """Verify that omitting critical subsystems (Brain, Actuator, Driver, Battery) fails validation."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    
    # Only a sensor and a chassis - no brain, motor, or battery
    incomplete_stack = [
        comp_map["acrylic-2wd"],
        comp_map["hcsr04"]
    ]
    
    report = validator.validate_component_configuration(incomplete_stack, budget=10000.0)
    assert report["status"] == "FAILED"
    subsystem_check = next(c for c in report["checks"] if c["name"] == "Essential Subsystem Completeness")
    assert subsystem_check["passed"] is False
    assert "Microcontroller" in subsystem_check["message"]
    assert "Motors" in subsystem_check["message"]
    assert "Battery" in subsystem_check["message"]

def test_electrical_voltage_safety_check():
    """Verify that a high-voltage battery connected to sensitive MCU without a buck regulator is flagged."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    
    # LiPo 3S (11.1V) with ESP32-S3 (3.3V) WITHOUT buck converter (lm2596)
    unregulated_stack = [
        comp_map["esp32-s3"],
        comp_map["dc-gearmotor-12v"],
        comp_map["l298n"],
        comp_map["lipo-3s"],
        comp_map["acrylic-2wd"]
    ]
    
    report = validator.validate_component_configuration(unregulated_stack, budget=20000.0)
    voltage_check = next(c for c in report["checks"] if c["name"] == "Voltage Compatibility & Regulation Check")
    assert voltage_check["passed"] is False
    assert "Regulator" in voltage_check["message"] or "blowout" in voltage_check["message"]

def test_budget_overrun_detection():
    """Verify that configurations exceeding the budget are flagged."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    
    expensive_stack = [
        comp_map["raspberry-pi-5"],
        comp_map["rplidar-a1"],
        comp_map["bldc-motor-350w"],
        comp_map["cytron-13a"],
        comp_map["lipo-4s"],
        comp_map["tracked-chassis"],
        comp_map["lm2596"]
    ]
    
    # Set tight budget of ₹5,000 for a ₹40,000+ stack
    report = validator.validate_component_configuration(expensive_stack, budget=5000.0)
    assert report["status"] == "FAILED"
    budget_check = next(c for c in report["checks"] if c["name"] == "Budget Compliance Check")
    assert budget_check["passed"] is False
    assert "exceeds" in budget_check["message"].lower()

def test_simulation_input_validation_valid():
    """Verify simulation input validation on valid SimulationRequest."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    valid_comps = [
        comp_map["arduino-uno-r3"],
        comp_map["dc-gearmotor-12v"],
        comp_map["l298n"],
        comp_map["lipo-3s"],
        comp_map["hcsr04"]
    ]
    env = repository.get_environment_by_id("warehouse")
    
    req = SimulationRequest(
        components=valid_comps,
        environment=env,
        tasks=["obstacle_avoidance"],
        start_point=[2, 2],
        goal_point=[20, 15]
    )
    
    val = validator.validate_simulation_input(req)
    assert val["status"] in ["PASSED", "WARNING"]
    assert val["failed_checks"] == 0
    assert any(c["name"] == "Simulation Hardware Readiness Check" and c["passed"] for c in val["checks"])
    assert any(c["name"] == "Environment Dimensional Integrity" and c["passed"] for c in val["checks"])
    assert any(c["name"] == "Waypoint Feasibility & Separation Check" and c["passed"] for c in val["checks"])

def test_simulation_input_validation_invalid_points():
    """Verify simulation input validation rejects identical or negative waypoint coordinates."""
    all_comps = repository.get_all_components()
    env = repository.get_environment_by_id("warehouse")
    
    # Identical start and goal
    req_identical = SimulationRequest(
        components=all_comps[:4],
        environment=env,
        tasks=["obstacle_avoidance"],
        start_point=[5, 5],
        goal_point=[5, 5]
    )
    val_identical = validator.validate_simulation_input(req_identical)
    assert val_identical["status"] == "FAILED"
    assert any("identical" in err.lower() for err in val_identical["errors"])

    # Negative coordinates
    req_negative = SimulationRequest(
        components=all_comps[:4],
        environment=env,
        tasks=["obstacle_avoidance"],
        start_point=[-1, 2],
        goal_point=[10, 10]
    )
    val_negative = validator.validate_simulation_input(req_negative)
    assert val_negative["status"] == "FAILED"
    assert any("non-negative" in err.lower() for err in val_negative["errors"])

def test_simulation_output_validation_bounds():
    """Verify that physically implausible simulation metrics are flagged."""
    env = repository.get_environment_by_id("warehouse")
    
    # Impossible telemetry: battery > 100%, obstacles avoided > encountered
    invalid_telemetry = {
        "distance_travelled_m": 50.0,
        "battery_consumed_pct": 145.0,  # invalid > 100%
        "obstacles_encountered": 5,
        "obstacles_avoided": 12,        # avoided > encountered
        "task_completion_rate_pct": 200.0,
        "navigation_success_rate_pct": 85.0,
        "overall_performance_score": 75.0,
        "average_speed_kmh": 0.0,       # distance > 0 with speed 0
        "estimated_operating_time_mins": 10.0
    }
    
    report = validator.validate_simulation_result(invalid_telemetry, env)
    assert report["status"] == "FAILED"
    assert report["failed_checks"] >= 2
    err_str = " ".join(report["errors"])
    assert "battery" in err_str.lower()
    assert "obstacles" in err_str.lower()

def test_end_to_end_simulation_includes_validation():
    """Verify that running a simulation through simulation_engine produces a full validation_report."""
    all_comps = repository.get_all_components()
    test_comps = [c for c in all_comps if c.id in ["esp32-s3", "dc-gearmotor-12v", "l298n", "lipo-3s", "hcsr04", "acrylic-2wd"]]
    env = repository.get_environment_by_id("indoor_room")
    
    req = SimulationRequest(
        components=test_comps,
        environment=env,
        tasks=["obstacle_avoidance"],
        start_point=[2, 2],
        goal_point=[15, 10]
    )
    result = simulation_engine.run_simulation(req)
    
    assert result.validation_report is not None
    assert "status" in result.validation_report
    assert "checks" in result.validation_report
    assert result.validation_report["total_checks"] >= 5
    assert "input_validation" in result.validation_report
    assert "output_validation" in result.validation_report

def test_api_validation_routes():
    """Verify the validation API route functions."""
    all_comps = repository.get_all_components()
    comp_dicts = [c.model_dump() for c in all_comps[:5]]
    
    # 1. Component validation route
    comp_data = validate_components({
        "components": comp_dicts,
        "budget": 25000.0,
        "purpose": "Warehouse Patrol Rover",
        "payload_kg": 1.5
    })
    assert "status" in comp_data
    assert "checks" in comp_data
    assert comp_data["total_checks"] >= 5

    # 2. Simulation validation route
    sim_data = validate_simulation({
        "simulation_result": {
            "distance_travelled_m": 20.0,
            "battery_consumed_pct": 15.0,
            "obstacles_encountered": 10,
            "obstacles_avoided": 8,
            "task_completion_rate_pct": 88.0,
            "navigation_success_rate_pct": 85.0,
            "overall_performance_score": 82.0,
            "average_speed_kmh": 3.0,
            "estimated_operating_time_mins": 5.0
        },
        "environment": repository.get_environment_by_id("warehouse").model_dump()
    })
    assert sim_data["status"] in ["PASSED", "WARNING"]
    assert sim_data["total_checks"] >= 4

    # 3. Simulation input validation route
    input_data = validate_simulation_inputs({
        "components": comp_dicts,
        "environment": repository.get_environment_by_id("warehouse").model_dump(),
        "tasks": ["obstacle_avoidance"],
        "start_point": [2, 2],
        "goal_point": [18, 12]
    })
    assert "status" in input_data
    assert "checks" in input_data
    assert input_data["total_checks"] >= 3
