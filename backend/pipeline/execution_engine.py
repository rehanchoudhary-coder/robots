import time
from typing import Dict, Any, Tuple, Optional
from backend.database.repository import repository
from backend.models.schemas import SimulationRequest
from backend.validation.validator import validator
from backend.analytics.diagram import block_diagram_generator
from backend.simulation.engine import simulation_engine
from backend.simulation.pathfinder import pathfinder, get_environment_obstacles
from backend.ml.evaluation import ml_evaluator
from backend.pipeline.configuration_manager import configuration_manager
from backend.pipeline.metrics_collector import metrics_collector

class ExecutionEngine:
    """
    Executes an individual scenario combining:
      - Feature 1: Validation Engine
      - Feature 2: Dynamic Block Diagram
      - Feature 3: Standard Datasheet References
      - Feature 4: Environment-Based Start/End Navigation
      - Feature 5: Automatic ML Best Model Predictions
      - Physics Simulation with ODE Engine
    """

    def execute_scenario(
        self,
        scenario_id: str,
        env_id: str,
        config_id: str,
        start_coord: Tuple[int, int],
        goal_coord: Tuple[int, int]
    ) -> Dict[str, Any]:
        """
        Executes a single scenario with complete isolation and exception handling.
        """
        start_time = time.time()
        try:
            # 1. Retrieve Environment & Obstacles
            env = repository.get_environment_by_id(env_id)
            if not env:
                raise ValueError(f"Environment '{env_id}' not found in database.")

            obstacles = get_environment_obstacles(env)

            # 2. Retrieve Robot Budget Configuration & Datasheets
            config = configuration_manager.get_configuration(config_id)
            if not config:
                raise ValueError(f"Configuration '{config_id}' not found.")

            comps = config["components"]

            # Feature 1: Component Validation
            comp_val = validator.validate_component_configuration(
                components=comps,
                budget=config["target_budget"],
                purpose=f"Autonomous navigation in {env.name}",
                payload_kg=config["payload_capacity_kg"]
            )

            # Feature 2: Block Diagram Generation
            diagram = block_diagram_generator.generate_diagram(comps)

            # Feature 3: Datasheet References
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

            # Feature 4: A* Pathfinding using Selected Start/Goal
            pathfinding_res = pathfinder.find_path(start_coord, goal_coord, obstacles)

            # Simulation Request & Input Validation
            sim_req = SimulationRequest(
                components=comps,
                environment=env,
                start_point=list(start_coord),
                goal_point=list(goal_coord),
                tasks=env.required_tasks[:3] if env.required_tasks else ["path_navigation", "obstacle_avoidance"]
            )
            input_val = validator.validate_simulation_input(sim_req)

            # Physics Simulation Run
            sim_res = simulation_engine.run_simulation(sim_req)
            output_val = validator.validate_simulation_result(sim_res.model_dump(), env)

            # Feature 5: ML Best Model Prediction with Robot Configuration & Navigation Inputs
            robot_chassis_weight = 0.64 if config_id == 'low_budget' else (2.18 if config_id == 'medium_budget' else 10.0)
            robot_total_weight = round(sum(getattr(c, 'weight_g', 50.0) for c in comps) / 1000.0 + robot_chassis_weight, 2)
            total_power_w = round(sum(getattr(c, 'power_consumption_mw', 100.0) for c in comps) / 1000.0, 2)

            ml_features = {
                'start_x': float(start_coord[0]),
                'start_y': float(start_coord[1]),
                'goal_x': float(goal_coord[0]),
                'goal_y': float(goal_coord[1]),
                'static_objects': float(len(obstacles)),
                'dynamic_objects': 4.0 if env_id == 'hospital' else 1.0,
                'path_length_m': float(pathfinding_res.get("path_length_m", 25.0)),
                'computation_time_ms': float(pathfinding_res.get("time_taken_ms", 15.0)),
                'robot_weight_kg': float(robot_total_weight),
                'battery_capacity_wh': float(config.get("battery_capacity_wh", 30.0)),
                'motor_power_w': float(total_power_w),
                'payload_capacity_kg': float(config.get("payload_capacity_kg", 2.0)),
                'max_speed_mps': float(config.get("max_speed_mps", 0.5))
            }
            ml_prediction = ml_evaluator.predict_with_best_models(ml_features)

            # Collect Metrics Across Categories
            metrics = metrics_collector.collect_metrics(
                config=config,
                environment=env,
                pathfinding_res=pathfinding_res,
                simulation_res=sim_res,
                start_coord=start_coord,
                goal_coord=goal_coord
            )

            exec_time_s = round(time.time() - start_time, 2)

            return {
                "scenario_id": scenario_id,
                "status": "COMPLETED",
                "environment_id": env_id,
                "environment_name": env.name,
                "config_id": config_id,
                "config_name": config["tier"],
                "start_coord": list(start_coord),
                "goal_coord": list(goal_coord),
                "planned_path": pathfinding_res.get("path", []),
                "pathfinding_summary": {
                    "path_length_m": pathfinding_res.get("path_length_m", 0.0),
                    "waypoints_visited": len(pathfinding_res.get("path", [])),
                    "computation_time_ms": pathfinding_res.get("time_taken_ms", 0.0)
                },
                "validation": {
                    "component_validation": comp_val,
                    "input_validation": input_val,
                    "output_validation": output_val,
                    "overall_validation_status": comp_val.get("status", "PASSED")
                },
                "block_diagram_summary": {
                    "total_nodes": diagram.get("total_nodes", 0),
                    "total_edges": diagram.get("total_edges", 0),
                    "subsystems": list(diagram.get("subsystems", {}).keys())
                },
                "datasheets_count": len(datasheets),
                "metrics": metrics,
                "ml_prediction": ml_prediction,
                "execution_duration_s": exec_time_s,
                "error": None
            }

        except Exception as e:
            exec_time_s = round(time.time() - start_time, 2)
            return {
                "scenario_id": scenario_id,
                "status": "FAILED",
                "environment_id": env_id,
                "environment_name": env_id.replace("_", " ").title(),
                "config_id": config_id,
                "config_name": config_id.replace("_", " ").title(),
                "start_coord": list(start_coord),
                "goal_coord": list(goal_coord),
                "planned_path": [],
                "pathfinding_summary": {},
                "validation": {"overall_validation_status": "FAILED"},
                "block_diagram_summary": {},
                "datasheets_count": 0,
                "metrics": {
                    "navigation": {"planned_path_length_m": 0, "actual_distance_m": 0, "completion_time_s": 0, "navigation_success": False, "obstacle_collision_count": 0, "path_efficiency_pct": 0, "pathfinding_time_ms": 0},
                    "energy": {"energy_consumed_wh": 0, "battery_capacity_wh": 0, "battery_consumed_pct": 0, "remaining_battery_pct": 0, "power_consumption_w": 0},
                    "robot": {"robot_speed_mps": 0, "payload_capacity_kg": 0, "sensor_range_m": 0, "obstacles_avoided": 0, "obstacles_encountered": 0, "obstacle_avoidance_rate_pct": 0, "task_completion_rate_pct": 0, "mission_success": False},
                    "financial": {"total_robot_cost_inr": 0, "target_budget_inr": 0, "cost_per_mission_inr": 0, "energy_cost_inr": 0}
                },
                "ml_prediction": None,
                "execution_duration_s": exec_time_s,
                "error": str(e)
            }

execution_engine = ExecutionEngine()
