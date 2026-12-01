from typing import List, Dict, Any
from backend.simulation.engine import simulation_engine
from backend.models.schemas import (
    ComparisonRequest,
    ComparisonResult,
    SimulationRequest,
    RobotConfigForComparison
)

class RobotComparisonEngine:
    def compare_robots(self, req: ComparisonRequest) -> ComparisonResult:
        config_a = req.robot_a
        config_b = req.robot_b

        # Run simulation for both configurations
        sim_a = simulation_engine.run_simulation(
            SimulationRequest(
                components=config_a.components,
                environment=config_a.environment,
                tasks=config_a.environment.required_tasks
            )
        )

        sim_b = simulation_engine.run_simulation(
            SimulationRequest(
                components=config_b.components,
                environment=config_b.environment,
                tasks=config_b.environment.required_tasks
            )
        )

        cost_a = sum(c.price for c in config_a.components)
        cost_b = sum(c.price for c in config_b.components)

        cost_comp = {config_a.name: round(cost_a, 2), config_b.name: round(cost_b, 2)}
        speed_comp = {config_a.name: sim_a.average_speed_kmh, config_b.name: sim_b.average_speed_kmh}
        batt_comp = {config_a.name: sim_a.estimated_operating_time_mins, config_b.name: sim_b.estimated_operating_time_mins}
        nav_comp = {config_a.name: sim_a.navigation_success_rate_pct, config_b.name: sim_b.navigation_success_rate_pct}
        task_comp = {config_a.name: sim_a.task_completion_rate_pct, config_b.name: sim_b.task_completion_rate_pct}
        overall_comp = {config_a.name: sim_a.overall_performance_score, config_b.name: sim_b.overall_performance_score}

        # Determine winner
        score_diff = sim_a.overall_performance_score - sim_b.overall_performance_score
        if abs(score_diff) < 2.0:
            # If scores are close, cheaper robot is higher efficiency
            winner = config_a.name if cost_a <= cost_b else config_b.name
        elif sim_a.overall_performance_score > sim_b.overall_performance_score:
            winner = config_a.name
        else:
            winner = config_b.name

        tradeoffs = []
        if cost_a < cost_b:
            tradeoffs.append(f"{config_a.name} is ₹{cost_b - cost_a:,.0f} cheaper than {config_b.name}.")
        elif cost_b < cost_a:
            tradeoffs.append(f"{config_b.name} is ₹{cost_a - cost_b:,.0f} cheaper than {config_a.name}.")

        if sim_a.estimated_operating_time_mins > sim_b.estimated_operating_time_mins:
            tradeoffs.append(f"{config_a.name} offers {sim_a.estimated_operating_time_mins - sim_b.estimated_operating_time_mins:.1f} mins longer battery runtime.")
        elif sim_b.estimated_operating_time_mins > sim_a.estimated_operating_time_mins:
            tradeoffs.append(f"{config_b.name} offers {sim_b.estimated_operating_time_mins - sim_a.estimated_operating_time_mins:.1f} mins longer battery runtime.")

        if sim_a.sensor_performance_pct > sim_b.sensor_performance_pct:
            tradeoffs.append(f"{config_a.name} has superior sensor perception coverage ({sim_a.sensor_performance_pct}% vs {sim_b.sensor_performance_pct}%).")
        elif sim_b.sensor_performance_pct > sim_a.sensor_performance_pct:
            tradeoffs.append(f"{config_b.name} has superior sensor perception coverage ({sim_b.sensor_performance_pct}% vs {sim_a.sensor_performance_pct}%).")

        summary = (
            f"Comparison Result: {winner} is recommended. "
            f"{config_a.name} achieved an overall performance score of {sim_a.overall_performance_score}/100 at ₹{cost_a:,.0f}, "
            f"while {config_b.name} achieved {sim_b.overall_performance_score}/100 at ₹{cost_b:,.0f}."
        )

        return ComparisonResult(
            cost_comparison=cost_comp,
            speed_comparison=speed_comp,
            battery_life_comparison=batt_comp,
            navigation_score_comparison=nav_comp,
            task_completion_comparison=task_comp,
            overall_score_comparison=overall_comp,
            winner=winner,
            recommendation_summary=summary,
            detailed_tradeoffs=tradeoffs
        )

comparison_engine = RobotComparisonEngine()
