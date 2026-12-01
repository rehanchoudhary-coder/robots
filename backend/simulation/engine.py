import math
from typing import List, Dict, Any, Tuple
from backend.config.settings import settings
from backend.models.schemas import (
    SimulationRequest,
    SimulationResult,
    ComponentItem,
    EnvironmentItem,
    SimulationWeights
)
from backend.simulation.pathfinder import pathfinder
from backend.validation.validator import validator

class SimulationEngine:
    """
    Measurable Simulation Engine for College Major Project.
    Calculates deterministic physics-based & empirical heuristic simulation telemetry.
    
    Formula Assumptions Documented:
    -------------------------------
    1. Distance (m) = Speed (m/s) * Simulation Time (s)
    2. Obstacles Encountered = Environment Obstacle Count * (Environment Size / 100)
    3. Obstacles Avoided % = Base Sensor Coverage % - (Density Penalty + Speed Risk)
    4. Task Completion Rate % = (Sensor Performance % * 0.4) + (Navigation Success % * 0.4) + (Torque Ratio * 0.2)
    5. Battery Consumption % = (Total Power Draw mW / Battery Capacity mWh) * Discharge Factor
    6. Overall Score = Weighted Combination of KPIs
    """

    def run_simulation(self, req: SimulationRequest) -> SimulationResult:
        comps = req.components
        env = req.environment
        weights = req.weights or SimulationWeights()

        # 0. Pre-simulation input validation
        input_validation = validator.validate_simulation_input(req, env)
        has_mcu = any(c.category in ["microcontroller", "processor"] for c in comps)
        has_sbc = any(c.category == "processor" for c in comps)
        has_lidar = any("lidar" in c.id or "360" in c.name.lower() for c in comps)
        has_camera = any("camera" in c.category or "cam" in c.id for c in comps)
        has_sonar = any("hcsr04" in c.id or "ultrasonic" in c.name.lower() for c in comps)
        has_imu = any("mpu6050" in c.id or "bno055" in c.id for c in comps)
        has_gps = any("neo-6m" in c.id or "gps" in c.name.lower() for c in comps)

        motors = [c for c in comps if c.category == "motors"]
        batt = next((c for c in comps if c.category == "battery"), None)
        chassis = next((c for c in comps if c.category == "chassis"), None)

        total_weight_kg = sum(c.weight_g for c in comps) / 1000.0
        total_power_mw = sum(c.power_consumption_mw for c in comps)

        # 2. Sensor Perception Coverage Score (0 - 100)
        sensor_score = 40.0
        if has_lidar:
            sensor_score += 45.0
        elif has_camera:
            sensor_score += 30.0
        elif has_sonar:
            sensor_score += 20.0
        if has_imu:
            sensor_score += 15.0
        sensor_score = min(99.0, max(20.0, sensor_score))

        # Lighting penalty for camera-only systems
        if env.lighting in ["low_dim", "dark"] and has_camera and not has_lidar:
            sensor_score -= 25.0

        # 3. Speed & Kinematics (km/h)
        base_speed = 3.5  # km/h
        if motors:
            avg_rating = sum(m.performance_rating for m in motors) / len(motors)
            base_speed += (avg_rating - 3.0) * 1.5
        
        # Heavy payload or tracked chassis speed adjustment
        if chassis and "tracked" in chassis.id:
            base_speed *= 0.8
        elif chassis and "mecanum" in chassis.id:
            base_speed *= 1.1

        # Terrain friction penalty
        if env.terrain_type in ["rocky_gravel", "soft_soil"]:
            base_speed *= 0.75

        avg_speed_kmh = max(0.5, round(base_speed, 2))

        # 4. Obstacle Encounter & Avoidance
        density_multiplier = {"low": 0.8, "medium": 1.2, "high": 1.8, "extreme": 2.5}.get(env.obstacle_density, 1.2)
        obstacles_encountered = int(round(env.obstacle_count * density_multiplier))

        avoidance_rate = sensor_score * 0.95
        if env.obstacle_density == "extreme":
            avoidance_rate -= 15.0
        elif env.obstacle_density == "high":
            avoidance_rate -= 8.0

        if not (has_lidar or has_sonar or has_camera):
            avoidance_rate = 30.0  # blind robot

        avoidance_rate = min(98.0, max(15.0, round(avoidance_rate, 1)))
        obstacles_avoided = int(round(obstacles_encountered * (avoidance_rate / 100.0)))

        # 5. Navigation Success Rate (%)
        nav_score = 50.0
        if has_sbc:
            nav_score += 25.0
        elif has_mcu:
            nav_score += 15.0

        if env.type == "outdoor" and has_gps:
            nav_score += 20.0
        elif env.type == "outdoor" and not has_gps:
            nav_score -= 25.0  # Lost outdoors without GPS

        if has_imu:
            nav_score += 10.0

        nav_difficulty_penalty = (env.navigation_difficulty - 5.0) * 4.0
        nav_score -= nav_difficulty_penalty
        navigation_success_pct = min(99.0, max(20.0, round(nav_score, 1)))

        # 6. Distance & Task Completion
        sim_duration_mins = 30.0
        distance_travelled_m = round((avg_speed_kmh * 1000.0 / 60.0) * sim_duration_mins * (navigation_success_pct / 100.0), 1)

        task_completion_pct = (navigation_success_pct * 0.5) + (avoidance_rate * 0.3) + (sensor_score * 0.2)
        task_completion_pct = min(99.0, max(10.0, round(task_completion_pct, 1)))

        # 7. Battery Consumption & Operating Time
        battery_wh = 24.4  # Default 3S LiPo Wh
        if batt:
            if "5000mAh" in batt.name or "4S" in batt.voltage:
                battery_wh = 74.0
            elif "18650" in batt.id:
                battery_wh = 22.2

        total_power_w = total_power_mw / 1000.0
        if total_power_w <= 0:
            total_power_w = 5.0

        # Environmental temperature factor (cold batteries discharge faster)
        temp_factor = 1.0
        if env.temperature_c < 0:
            temp_factor = 1.3
        elif env.temperature_c > 35:
            temp_factor = 1.15

        operating_hours = (battery_wh * 0.8) / (total_power_w * temp_factor)
        est_operating_time_mins = round(operating_hours * 60.0, 1)

        # Battery consumed during 30 min simulation run
        battery_consumed_pct = min(100.0, round((30.0 / max(1.0, est_operating_time_mins)) * 100.0, 1))
        battery_efficiency_pct = max(10.0, round(100.0 - battery_consumed_pct, 1))

        # 8. Overall Performance Score Calculation
        overall_score = (
            (task_completion_pct * weights.weight_task_completion) +
            (navigation_success_pct * weights.weight_navigation) +
            (avoidance_rate * weights.weight_obstacle_avoidance) +
            (battery_efficiency_pct * weights.weight_battery_efficiency) +
            (min(100.0, avg_speed_kmh * 15.0) * weights.weight_speed)
        )
        overall_score = min(99.0, max(15.0, round(overall_score, 1)))

        # Build Explanation Summary
        explanation = (
            f"The robot achieved an overall performance score of {overall_score}/100 in {env.name}. "
            f"It successfully completed {task_completion_pct}% of the assigned tasks, covering {distance_travelled_m}m "
            f"and avoiding {obstacles_avoided} out of {obstacles_encountered} encountered obstacles. "
        )
        if battery_consumed_pct > 60:
            explanation += f"Battery consumption was high ({battery_consumed_pct}% consumed in 30 mins) due to {total_power_w:.1f}W power draw under {env.obstacle_density} obstacle density."
        else:
            explanation += f"Battery consumption was efficient ({battery_consumed_pct}% consumed), providing an estimated operating runtime of {est_operating_time_mins} minutes."

        chart_data = [
            {"metric": "Task Completion", "value": task_completion_pct, "color": "#4F9C8F"},
            {"metric": "Navigation Success", "value": navigation_success_pct, "color": "#3B82F6"},
            {"metric": "Obstacle Avoidance", "value": avoidance_rate, "color": "#10B981"},
            {"metric": "Battery Efficiency", "value": battery_efficiency_pct, "color": "#F59E0B"},
            {"metric": "Sensor Performance", "value": sensor_score, "color": "#A78BFA"},
            {"metric": "Overall Score", "value": overall_score, "color": "#D4A574"}
        ]

        metrics_breakdown = {
            "task_completion_pct": task_completion_pct,
            "navigation_success_pct": navigation_success_pct,
            "obstacle_avoidance_pct": avoidance_rate,
            "battery_efficiency_pct": battery_efficiency_pct,
            "sensor_performance_pct": sensor_score,
            "speed_score": min(100.0, avg_speed_kmh * 15.0)
        }

        # Environment-dependent start and end point resolution & validation
        start_pt = req.start_point
        goal_pt = req.goal_point

        if not start_pt or len(start_pt) < 2:
            if env.predefined_waypoints and len(env.predefined_waypoints) >= 2:
                wp0 = env.predefined_waypoints[0]
                start_pt = [getattr(wp0, "x", wp0.get("x", 2) if isinstance(wp0, dict) else 2),
                            getattr(wp0, "y", wp0.get("y", 2) if isinstance(wp0, dict) else 2)]
            else:
                start_pt = [2, 2]

        if not goal_pt or len(goal_pt) < 2:
            if env.predefined_waypoints and len(env.predefined_waypoints) >= 2:
                wp_end = env.predefined_waypoints[-1]
                goal_pt = [getattr(wp_end, "x", wp_end.get("x", 24) if isinstance(wp_end, dict) else 24),
                           getattr(wp_end, "y", wp_end.get("y", 14) if isinstance(wp_end, dict) else 14)]
            else:
                goal_pt = [24, 14]

        start_pt = [int(start_pt[0]), int(start_pt[1])]
        goal_pt = [int(goal_pt[0]), int(goal_pt[1])]

        # Derive obstacle set for spatial simulation pathfinding
        from backend.simulation.pathfinder import get_environment_obstacles
        obs_set = get_environment_obstacles(env)
        obs_set = {(ox, oy) for (ox, oy) in obs_set if (ox, oy) != (start_pt[0], start_pt[1]) and (ox, oy) != (goal_pt[0], goal_pt[1])}

        path_result = pathfinder.find_path((start_pt[0], start_pt[1]), (goal_pt[0], goal_pt[1]), obs_set)
        planned_path = [[int(pt[0]), int(pt[1])] for pt in path_result["path"]]
        path_length_m = float(path_result["path_length_m"])

        result_payload = {
            "distance_travelled_m": distance_travelled_m,
            "obstacles_encountered": obstacles_encountered,
            "obstacles_avoided": obstacles_avoided,
            "task_completion_rate_pct": task_completion_pct,
            "battery_consumed_pct": battery_consumed_pct,
            "estimated_operating_time_mins": est_operating_time_mins,
            "average_speed_kmh": avg_speed_kmh,
            "navigation_success_rate_pct": navigation_success_pct,
            "sensor_performance_pct": sensor_score,
            "overall_performance_score": overall_score,
            "metrics_breakdown": metrics_breakdown,
            "simple_explanation": explanation,
            "chart_data": chart_data,
            "planned_path": planned_path,
            "path_length_m": path_length_m
        }

        # Validate simulation telemetry against theoretical, physical, and environmental constraints
        output_validation = validator.validate_simulation_result(result_payload, env)

        # Merge input & output validation checks into a unified validation report
        combined_checks = input_validation["checks"] + output_validation["checks"]
        combined_errors = input_validation["errors"] + output_validation["errors"]
        combined_warnings = input_validation["warnings"] + output_validation["warnings"]

        passed_count = sum(1 for c in combined_checks if c["passed"])
        failed_count = sum(1 for c in combined_checks if not c["passed"] and c["severity"] == "ERROR")
        warning_count = sum(1 for c in combined_checks if not c["passed"] and c["severity"] == "WARNING")

        if failed_count > 0:
            sim_status = "FAILED"
            sum_text = f"Simulation validation failed ({failed_count} physics/input error(s))."
        elif warning_count > 0:
            sim_status = "WARNING"
            sum_text = f"Simulation telemetry validated with {warning_count} boundary warning(s)."
        else:
            sim_status = "PASSED"
            sum_text = "Simulation inputs and output telemetry fully validated against kinematic, spatial, and energy constraints."

        val_report = {
            "status": sim_status,
            "total_checks": len(combined_checks),
            "passed_checks": passed_count,
            "failed_checks": failed_count,
            "warning_checks": warning_count,
            "checks": combined_checks,
            "errors": combined_errors,
            "warnings": combined_warnings,
            "summary": sum_text,
            "input_validation": input_validation,
            "output_validation": output_validation
        }
        result_payload["validation_report"] = val_report

        return SimulationResult(**result_payload)

    def calculate_live_performance_score(
        self,
        distance_travelled_m: float,
        duration_seconds: float,
        goal_distance_remaining_m: float,
        initial_goal_distance_m: float,
        collisions_count: int,
        near_misses_count: int,
        heading_changes_rad: float,
        battery_consumed_pct: float,
        is_goal_reached: bool = False
    ) -> Dict[str, Any]:
        """
        Dynamically calculates the 0-100 Robosim performance score from actual telemetry:
        Rating = 0.25 * Navigation + 0.25 * Safety + 0.20 * Goal Progress + 0.15 * Stability + 0.15 * Energy Efficiency
        """
        is_warmup = duration_seconds < 1.5

        # 1. Navigation Efficiency (25%): Direct progress towards goal vs distance travelled
        direct_progress = max(0.0, initial_goal_distance_m - goal_distance_remaining_m)
        if distance_travelled_m > 0.2:
            efficiency_ratio = direct_progress / distance_travelled_m
            nav_score = min(100.0, max(20.0, efficiency_ratio * 110.0))
        else:
            nav_score = 100.0

        # 2. Obstacle Avoidance / Safety (25%): Collisions penalty
        safety_score = max(0.0, min(100.0, 100.0 - (collisions_count * 25.0) - (near_misses_count * 0.5)))

        # 3. Goal Progress (20%): Fraction of journey completed
        if initial_goal_distance_m > 0.1:
            fraction = max(0.0, 1.0 - (goal_distance_remaining_m / initial_goal_distance_m))
            goal_score = min(100.0, round(fraction * 100.0, 1))
        else:
            goal_score = 100.0
        if is_goal_reached:
            goal_score = 100.0

        # 4. Movement Stability (15%): Low unnecessary yaw jitter / oscillation
        stability_score = 100.0
        if distance_travelled_m > 0.5:
            turn_per_meter = heading_changes_rad / distance_travelled_m
            instability = max(0.0, turn_per_meter - 1.2)
            stability_score = min(100.0, max(25.0, 100.0 - (instability * 22.0)))

        # 5. Energy Efficiency (15%): Useful progress per battery % consumed
        energy_score = 100.0
        if battery_consumed_pct > 0.2:
            progress_per_pct = direct_progress / battery_consumed_pct
            energy_score = min(100.0, max(30.0, (progress_per_pct / 1.8) * 100.0))

        # Composite weighted formula
        rating = (
            0.25 * nav_score +
            0.25 * safety_score +
            0.20 * goal_score +
            0.15 * stability_score +
            0.15 * energy_score
        )
        rating = min(100.0, max(0.0, round(rating, 1)))

        return {
            "navigation_score": round(nav_score, 1),
            "safety_score": round(safety_score, 1),
            "goal_progress_score": round(goal_score, 1),
            "stability_score": round(stability_score, 1),
            "energy_efficiency_score": round(energy_score, 1),
            "composite_rating": rating,
            "is_warmup": is_warmup,
            "duration_seconds": round(duration_seconds, 2),
            "status": "Goal Reached" if is_goal_reached else ("Collisions Detected" if collisions_count > 0 else "Navigating Planned Route")
        }

simulation_engine = SimulationEngine()

