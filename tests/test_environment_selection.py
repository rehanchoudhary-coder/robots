import pytest
from backend.database.repository import repository
from backend.models.schemas import SimulationRequest, EnvironmentItem
from backend.validation.validator import validator
from backend.simulation.engine import simulation_engine
from backend.simulation.pathfinder import pathfinder, get_environment_obstacles

def test_agriculture_environment_data():
    """Verify Agriculture environment exists with correct parameters, obstacles and waypoints."""
    env = repository.get_environment_by_id("agricultural_field")
    assert env is not None
    assert env.id == "agricultural_field"
    assert env.size_sq_m == 5000.0
    assert len(env.predefined_waypoints) >= 4
    
    # Check key agriculture waypoints
    wp_names = [wp["name"] for wp in env.predefined_waypoints]
    assert any("Gate" in name for name in wp_names)
    assert any("Crop" in name or "Silo" in name for name in wp_names)

    # Obstacles exist and are deterministic
    agri_obs = get_environment_obstacles(env)
    assert len(agri_obs) > 5
    # Waypoints do not collide with obstacles
    for wp in env.predefined_waypoints:
        assert (wp["x"], wp["y"]) not in agri_obs

def test_hospital_environment_data():
    """Verify Hospital environment exists with correct parameters, obstacles and waypoints."""
    env = repository.get_environment_by_id("hospital")
    assert env is not None
    assert env.id == "hospital"
    assert env.size_sq_m == 300.0
    assert len(env.predefined_waypoints) >= 4

    # Check key hospital waypoints
    wp_names = [wp["name"] for wp in env.predefined_waypoints]
    assert any("Reception" in name for name in wp_names)
    assert any("Pharmacy" in name or "ICU" in name for name in wp_names)

    # Obstacles exist and are deterministic
    hosp_obs = get_environment_obstacles(env)
    assert len(hosp_obs) > 5
    # Waypoints do not collide with obstacles
    for wp in env.predefined_waypoints:
        assert (wp["x"], wp["y"]) not in hosp_obs

def test_identical_start_and_end_point_rejected():
    """Ensure identical start and end points fail validation with clear error."""
    env = repository.get_environment_by_id("agricultural_field")
    comps = repository.get_all_components()[:5]

    req = SimulationRequest(
        components=comps,
        environment=env,
        start_point=[2, 2],
        goal_point=[2, 2]
    )
    res = validator.validate_simulation_input(req)
    assert res["status"] == "FAILED"
    assert any("identical" in err.lower() for err in res["errors"])

def test_coordinates_outside_map_boundaries_rejected():
    """Ensure coordinates exceeding map grid (30x20) fail validation."""
    env = repository.get_environment_by_id("hospital")
    comps = repository.get_all_components()[:5]

    # Exceeding width (35 > 30)
    req_out_x = SimulationRequest(
        components=comps,
        environment=env,
        start_point=[2, 2],
        goal_point=[35, 10]
    )
    res_x = validator.validate_simulation_input(req_out_x)
    assert res_x["status"] == "FAILED"
    assert any("exceed" in err.lower() or "grid" in err.lower() for err in res_x["errors"])

    # Exceeding height (25 > 20)
    req_out_y = SimulationRequest(
        components=comps,
        environment=env,
        start_point=[2, 2],
        goal_point=[10, 25]
    )
    res_y = validator.validate_simulation_input(req_out_y)
    assert res_y["status"] == "FAILED"

    # Negative coordinates
    req_neg = SimulationRequest(
        components=comps,
        environment=env,
        start_point=[-3, 2],
        goal_point=[10, 10]
    )
    res_neg = validator.validate_simulation_input(req_neg)
    assert res_neg["status"] == "FAILED"
    assert any("non-negative" in err.lower() for err in res_neg["errors"])

def test_point_inside_obstacle_rejected():
    """Ensure start or goal points placed directly on an obstacle are detected and rejected."""
    env_agri = repository.get_environment_by_id("agricultural_field")
    comps = repository.get_all_components()[:5]
    agri_obs = list(get_environment_obstacles(env_agri))
    assert len(agri_obs) > 0
    obs_point = list(agri_obs[0])

    # Start point on obstacle
    req_start_obs = SimulationRequest(
        components=comps,
        environment=env_agri,
        start_point=obs_point,
        goal_point=[26, 16]
    )
    res_start = validator.validate_simulation_input(req_start_obs)
    assert res_start["status"] == "FAILED"
    assert any("inside an obstacle" in err.lower() for err in res_start["errors"])

    # Goal point on obstacle
    req_goal_obs = SimulationRequest(
        components=comps,
        environment=env_agri,
        start_point=[2, 2],
        goal_point=obs_point
    )
    res_goal = validator.validate_simulation_input(req_goal_obs)
    assert res_goal["status"] == "FAILED"
    assert any("inside an obstacle" in err.lower() for err in res_goal["errors"])

def test_valid_start_and_end_points_pass():
    """Ensure valid, separated, obstacle-free points pass validation."""
    env = repository.get_environment_by_id("agricultural_field")
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    comps = [
        comp_map["arduino-uno-r3"],
        comp_map["dc-gearmotor-12v"],
        comp_map["l298n"],
        comp_map["lipo-3s"],
        comp_map["hcsr04"]
    ]

    req = SimulationRequest(
        components=comps,
        environment=env,
        start_point=[2, 2],
        goal_point=[26, 16]
    )
    res = validator.validate_simulation_input(req)
    assert res["status"] in ["PASSED", "WARNING"]
    assert res["failed_checks"] == 0

def test_simulation_uses_selected_points_not_hardcoded():
    """Ensure simulation executes with the exact selected start and goal points."""
    env = repository.get_environment_by_id("agricultural_field")
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    comps = [
        comp_map["arduino-uno-r3"],
        comp_map["dc-gearmotor-12v"],
        comp_map["l298n"],
        comp_map["lipo-3s"],
        comp_map["hcsr04"]
    ]

    # Test route A: (2, 2) to (8, 6)
    req_a = SimulationRequest(
        components=comps,
        environment=env,
        start_point=[2, 2],
        goal_point=[8, 6]
    )
    result_a = simulation_engine.run_simulation(req_a)
    assert result_a.planned_path is not None
    assert result_a.planned_path[0] == [2, 2]
    assert result_a.planned_path[-1] == [8, 6]
    length_a = result_a.path_length_m

    # Test route B: (2, 2) to (26, 16)
    req_b = SimulationRequest(
        components=comps,
        environment=env,
        start_point=[2, 2],
        goal_point=[26, 16]
    )
    result_b = simulation_engine.run_simulation(req_b)
    assert result_b.planned_path is not None
    assert result_b.planned_path[0] == [2, 2]
    assert result_b.planned_path[-1] == [26, 16]
    length_b = result_b.path_length_m

    # Route B is much longer than Route A
    assert length_b > length_a
    assert length_a > 0
