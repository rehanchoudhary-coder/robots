from backend.database.repository import repository
from backend.models.schemas import SimulationRequest
from backend.simulation.engine import simulation_engine

def test_simulation_run_returns_measurable_results():
    all_comps = repository.get_all_components()
    test_comps = [c for c in all_comps if c.id in ["esp32-s3", "dc-gearmotor-12v", "l298n", "lipo-3s", "hcsr04", "acrylic-2wd"]]
    env = repository.get_environment_by_id("indoor_room") or repository.get_all_environments()[0]

    req = SimulationRequest(
        components=test_comps,
        environment=env,
        tasks=["obstacle_avoidance"]
    )
    res = simulation_engine.run_simulation(req)

    assert res.distance_travelled_m > 0
    assert res.obstacles_encountered >= 0
    assert res.obstacles_avoided <= res.obstacles_encountered
    assert 0 <= res.task_completion_rate_pct <= 100
    assert 0 <= res.battery_consumed_pct <= 100
    assert res.estimated_operating_time_mins > 0
    assert 0 <= res.overall_performance_score <= 100
    assert len(res.chart_data) == 6

def test_dynamic_rating_formula_evolution():
    # 1. Early / Warm-up state
    early_score = simulation_engine.calculate_live_performance_score(
        distance_travelled_m=0.5,
        duration_seconds=1.0,
        goal_distance_remaining_m=4.5,
        initial_goal_distance_m=5.0,
        collisions_count=0,
        near_misses_count=0,
        heading_changes_rad=0.2,
        battery_consumed_pct=0.1,
        is_goal_reached=False
    )
    assert early_score["is_warmup"] is True
    assert 0 <= early_score["composite_rating"] <= 100

    # 2. Mid-run with collisions vs clean run
    clean_score = simulation_engine.calculate_live_performance_score(
        distance_travelled_m=4.0,
        duration_seconds=10.0,
        goal_distance_remaining_m=1.0,
        initial_goal_distance_m=5.0,
        collisions_count=0,
        near_misses_count=1,
        heading_changes_rad=1.5,
        battery_consumed_pct=2.0,
        is_goal_reached=False
    )

    collision_score = simulation_engine.calculate_live_performance_score(
        distance_travelled_m=4.0,
        duration_seconds=10.0,
        goal_distance_remaining_m=1.0,
        initial_goal_distance_m=5.0,
        collisions_count=2,
        near_misses_count=3,
        heading_changes_rad=1.5,
        battery_consumed_pct=2.0,
        is_goal_reached=False
    )

    # Collision score must be strictly lower due to safety penalties
    assert collision_score["safety_score"] < clean_score["safety_score"]
    assert collision_score["composite_rating"] < clean_score["composite_rating"]

    # 3. Running for 1s vs 10s does not return identical hardcoded values
    assert early_score["duration_seconds"] != clean_score["duration_seconds"]
    assert early_score["composite_rating"] != clean_score["composite_rating"]

def test_independent_robot_path_planning():
    from backend.simulation.pathfinder import AStarPathfinder
    pf = AStarPathfinder(width=20, height=20)
    obstacles = {(5, 5), (5, 6), (5, 7), (6, 5)}

    # Robot A starts at (2, 2) going to (10, 10)
    path_a = pf.find_path((2, 2), (10, 10), obstacles)

    # Robot B starts at (2, 12) going to (10, 2)
    path_b = pf.find_path((2, 12), (10, 2), obstacles)

    assert path_a["status"] == "SUCCESS"
    assert path_b["status"] == "SUCCESS"
    assert path_a["path"] != path_b["path"]
    assert path_a["waypoints_count"] > 0
    assert path_b["waypoints_count"] > 0

