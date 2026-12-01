import math
from typing import Dict, Any, List

class MetricsCollector:
    """
    Standardized metrics collector for the 6-scenario robotics pipeline.
    Calculates Navigation, Energy, Robot Performance, and Financial metrics.
    """

    ELECTRICITY_COST_PER_KWH = 8.50 # INR per kWh standard commercial tariff
    DESIGN_LIFETIME_MISSIONS = 1000 # Standard amortized mission cycles

    def collect_metrics(
        self,
        config: Dict[str, Any],
        environment: Any,
        pathfinding_res: Dict[str, Any],
        simulation_res: Any,
        start_coord: tuple,
        goal_coord: tuple
    ) -> Dict[str, Any]:
        """
        Gathers and computes unified metrics across all 4 categories.
        """
        # 1. Navigation Metrics
        path = pathfinding_res.get("path", [])
        planned_dist = float(pathfinding_res.get("path_length_m", 0.0))
        actual_dist = getattr(simulation_res, "distance_travelled_m", planned_dist)

        speed_mps = config.get("max_speed_mps", 0.5)
        # Time = distance / speed adjusted for obstacle slowdown
        avoidance_factor = 1.0 + (0.15 * max(0, simulation_res.obstacles_encountered - simulation_res.obstacles_avoided))
        completion_time_s = round((actual_dist / max(0.1, speed_mps)) * avoidance_factor, 1)

        # Path efficiency: direct Euclidean displacement / actual distance
        euclidean_dist = math.sqrt((goal_coord[0] - start_coord[0])**2 + (goal_coord[1] - start_coord[1])**2)
        path_efficiency_pct = round((euclidean_dist / max(1.0, actual_dist)) * 100.0, 1)

        collisions = max(0, simulation_res.obstacles_encountered - simulation_res.obstacles_avoided)
        task_comp = float(getattr(simulation_res, "task_completion_rate_pct", 85.0))
        nav_success = (task_comp >= 75.0) and (collisions <= 1)

        # 2. Energy Metrics
        bat_capacity_wh = float(config.get("battery_capacity_wh", 30.0))
        bat_consumed_pct = float(getattr(simulation_res, "battery_consumed_pct", 15.0))
        energy_consumed_wh = round((bat_consumed_pct / 100.0) * bat_capacity_wh, 2)
        remaining_battery_pct = round(max(0.0, 100.0 - bat_consumed_pct), 1)

        # Average Power = Energy (Wh) / Time (hours)
        time_hours = max(0.001, completion_time_s / 3600.0)
        power_consumption_w = round(energy_consumed_wh / time_hours, 1)

        # 3. Robot Performance Metrics
        avoided_pct = round(
            (simulation_res.obstacles_avoided / max(1, simulation_res.obstacles_encountered)) * 100.0, 1
        ) if simulation_res.obstacles_encountered > 0 else 100.0

        # 4. Financial Metrics
        total_cost = float(config.get("total_cost", 10000.0))
        cost_per_mission = round(total_cost / self.DESIGN_LIFETIME_MISSIONS, 2)
        energy_cost_inr = round((energy_consumed_wh / 1000.0) * self.ELECTRICITY_COST_PER_KWH, 4)

        return {
            "navigation": {
                "planned_path_length_m": planned_dist,
                "actual_distance_m": actual_dist,
                "completion_time_s": completion_time_s,
                "navigation_success": nav_success,
                "obstacle_collision_count": collisions,
                "path_efficiency_pct": path_efficiency_pct,
                "pathfinding_time_ms": float(pathfinding_res.get("time_taken_ms", 12.5))
            },
            "energy": {
                "energy_consumed_wh": energy_consumed_wh,
                "battery_capacity_wh": bat_capacity_wh,
                "battery_consumed_pct": bat_consumed_pct,
                "remaining_battery_pct": remaining_battery_pct,
                "power_consumption_w": power_consumption_w
            },
            "robot": {
                "robot_speed_mps": speed_mps,
                "payload_capacity_kg": float(config.get("payload_capacity_kg", 2.0)),
                "sensor_range_m": float(config.get("sensor_range_m", 5.0)),
                "obstacles_avoided": int(simulation_res.obstacles_avoided),
                "obstacles_encountered": int(simulation_res.obstacles_encountered),
                "obstacle_avoidance_rate_pct": avoided_pct,
                "task_completion_rate_pct": task_comp,
                "mission_success": nav_success
            },
            "financial": {
                "total_robot_cost_inr": total_cost,
                "target_budget_inr": float(config.get("target_budget", 10000.0)),
                "cost_per_mission_inr": cost_per_mission,
                "energy_cost_inr": energy_cost_inr
            }
        }

metrics_collector = MetricsCollector()
