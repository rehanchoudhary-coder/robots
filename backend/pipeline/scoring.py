from typing import Dict, Any, List, Optional

class PerformanceScorer:
    """
    Transparent, configurable performance scoring engine for the 6-scenario pipeline.
    Weights:
      - Navigation Efficiency: 25%
      - Energy Efficiency: 25%
      - Mission Success: 25%
      - Obstacle Avoidance: 15%
      - Cost Efficiency: 10%
    """

    DEFAULT_WEIGHTS = {
        "navigation_efficiency": 0.25,
        "energy_efficiency": 0.25,
        "mission_success": 0.25,
        "obstacle_avoidance": 0.15,
        "cost_efficiency": 0.10
    }

    def __init__(self, weights: Optional[Dict[str, float]] = None):
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        # Verify weight normalization
        total_w = sum(self.weights.values())
        if abs(total_w - 1.0) > 0.01:
            self.weights = {k: v / total_w for k, v in self.weights.items()}

    def score_scenarios(self, scenarios: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalizes metrics across available scenarios and calculates individual and composite scores.
        """
        if not scenarios:
            return scenarios

        # Extract values for normalization
        nav_effs = [s["metrics"]["navigation"]["path_efficiency_pct"] for s in scenarios]
        # Energy efficiency: higher battery remaining or lower consumed Wh per meter
        # Wh/m = energy_consumed_wh / actual_distance_m
        wh_per_m = [
            s["metrics"]["energy"]["energy_consumed_wh"] / max(1.0, s["metrics"]["navigation"]["actual_distance_m"])
            for s in scenarios
        ]
        success_rates = [s["metrics"]["robot"]["task_completion_rate_pct"] for s in scenarios]
        avoid_rates = [s["metrics"]["robot"]["obstacle_avoidance_rate_pct"] for s in scenarios]
        costs = [s["metrics"]["financial"]["total_robot_cost_inr"] for s in scenarios]

        min_wh_m, max_wh_m = min(wh_per_m), max(wh_per_m)
        min_cost, max_cost = min(costs), max(costs)
        min_nav, max_nav = min(nav_effs), max(nav_effs)

        for i, s in enumerate(scenarios):
            m = s["metrics"]

            # 1. Navigation Efficiency Score (0-100)
            if max_nav > min_nav:
                nav_score = 50.0 + 50.0 * (nav_effs[i] - min_nav) / (max_nav - min_nav)
            else:
                nav_score = nav_effs[i]
            nav_score = min(100.0, max(0.0, nav_score))

            # 2. Energy Efficiency Score (0-100, lower Wh/m is better)
            if max_wh_m > min_wh_m:
                energy_score = 100.0 - (80.0 * (wh_per_m[i] - min_wh_m) / (max_wh_m - min_wh_m))
            else:
                energy_score = 85.0
            energy_score = min(100.0, max(0.0, energy_score))

            # 3. Mission Success Score (0-100)
            task_pct = success_rates[i]
            nav_ok = m["navigation"]["navigation_success"]
            success_score = task_pct if nav_ok else task_pct * 0.5
            success_score = min(100.0, max(0.0, success_score))

            # 4. Obstacle Avoidance Score (0-100)
            avoid_score = avoid_rates[i]

            # 5. Cost Efficiency Score (0-100, lower cost gives higher score)
            if max_cost > min_cost:
                cost_score = 100.0 - (60.0 * (costs[i] - min_cost) / (max_cost - min_cost))
            else:
                cost_score = 80.0
            cost_score = min(100.0, max(0.0, cost_score))

            # Composite Weighted Overall Score
            overall = (
                self.weights["navigation_efficiency"] * nav_score +
                self.weights["energy_efficiency"] * energy_score +
                self.weights["mission_success"] * success_score +
                self.weights["obstacle_avoidance"] * avoid_score +
                self.weights["cost_efficiency"] * cost_score
            )
            overall = round(min(100.0, max(0.0, overall)), 1)

            s["scores"] = {
                "overall_score": overall,
                "navigation_score": round(nav_score, 1),
                "energy_score": round(energy_score, 1),
                "mission_success_score": round(success_score, 1),
                "obstacle_avoidance_score": round(avoid_score, 1),
                "cost_efficiency_score": round(cost_score, 1),
                "weights_applied": self.weights
            }
            s["overall_score"] = overall

        return scenarios

    def evaluate_leaders(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Identifies the best overall, most cost-effective, most energy-efficient,
        and top environment/budget configurations based on empirical results.
        """
        if not scenarios:
            return {}

        best_overall = max(scenarios, key=lambda s: s.get("overall_score", 0.0))
        most_cost_effective = max(scenarios, key=lambda s: (s.get("overall_score", 0.0) / max(1000.0, s["metrics"]["financial"]["total_robot_cost_inr"])))
        most_energy_efficient = min(scenarios, key=lambda s: s["metrics"]["energy"]["energy_consumed_wh"])

        # Best environment average
        env_scores = {}
        for s in scenarios:
            eid = s["environment_id"]
            env_scores.setdefault(eid, []).append(s.get("overall_score", 0.0))
        env_avgs = {eid: sum(scores)/len(scores) for eid, scores in env_scores.items()}
        best_env = max(env_avgs, key=env_avgs.get)

        # Best budget average
        cfg_scores = {}
        for s in scenarios:
            cid = s["config_id"]
            cfg_scores.setdefault(cid, []).append(s.get("overall_score", 0.0))
        cfg_avgs = {cid: sum(scores)/len(scores) for cid, scores in cfg_scores.items()}
        best_cfg = max(cfg_avgs, key=cfg_avgs.get)

        return {
            "best_overall_scenario": {
                "scenario_id": best_overall["scenario_id"],
                "environment_id": best_overall["environment_id"],
                "config_id": best_overall["config_id"],
                "score": best_overall.get("overall_score", 0.0),
                "summary": f"{best_overall['config_name']} in {best_overall['environment_name']} scored {best_overall.get('overall_score')}/100."
            },
            "most_cost_effective_scenario": {
                "scenario_id": most_cost_effective["scenario_id"],
                "environment_id": most_cost_effective["environment_id"],
                "config_id": most_cost_effective["config_id"],
                "cost_inr": most_cost_effective["metrics"]["financial"]["total_robot_cost_inr"],
                "score": most_cost_effective.get("overall_score", 0.0),
                "summary": f"{most_cost_effective['config_name']} provides highest score per Rupee spent (₹{most_cost_effective['metrics']['financial']['total_robot_cost_inr']:,.0f})."
            },
            "most_energy_efficient_scenario": {
                "scenario_id": most_energy_efficient["scenario_id"],
                "environment_id": most_energy_efficient["environment_id"],
                "config_id": most_energy_efficient["config_id"],
                "energy_consumed_wh": most_energy_efficient["metrics"]["energy"]["energy_consumed_wh"],
                "summary": f"{most_energy_efficient['config_name']} in {most_energy_efficient['environment_name']} used lowest energy ({most_energy_efficient['metrics']['energy']['energy_consumed_wh']} Wh)."
            },
            "best_performing_environment": {
                "environment_id": best_env,
                "average_score": round(env_avgs[best_env], 1)
            },
            "best_performing_budget_configuration": {
                "config_id": best_cfg,
                "average_score": round(cfg_avgs[best_cfg], 1)
            }
        }

performance_scorer = PerformanceScorer()
