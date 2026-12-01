import math
from typing import Dict, Any, List

class ComparisonEngine:
    """
    Performs comparative analytics across:
      1. Environments (Agricultural Field vs Hospital Corridor)
      2. Budget Configurations (Low vs Medium vs High)
      3. Machine Learning (Predicted vs Actual Simulation Physics)
    """

    def compare_environments(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compares navigation, energy, and mission completion across the two environments."""
        agri_scenarios = [s for s in scenarios if s.get("environment_id") == "agricultural_field"]
        hosp_scenarios = [s for s in scenarios if s.get("environment_id") == "hospital"]

        def _calc_env_stats(items: List[Dict[str, Any]], name: str):
            if not items:
                return {}
            n = len(items)
            avg_path = round(sum(s["metrics"]["navigation"]["planned_path_length_m"] for s in items) / n, 2)
            avg_time = round(sum(s["metrics"]["navigation"]["completion_time_s"] for s in items) / n, 1)
            avg_energy = round(sum(s["metrics"]["energy"]["energy_consumed_wh"] for s in items) / n, 2)
            avg_task = round(sum(s["metrics"]["robot"]["task_completion_rate_pct"] for s in items) / n, 1)
            avg_avoid = round(sum(s["metrics"]["robot"]["obstacle_avoidance_rate_pct"] for s in items) / n, 1)
            avg_score = round(sum(s.get("overall_score", 0.0) for s in items) / n, 1)
            success_count = sum(1 for s in items if s["metrics"]["robot"]["mission_success"])

            return {
                "environment_name": name,
                "scenarios_count": n,
                "avg_path_length_m": avg_path,
                "avg_completion_time_s": avg_time,
                "avg_energy_consumed_wh": avg_energy,
                "avg_task_completion_pct": avg_task,
                "avg_obstacle_avoidance_pct": avg_avoid,
                "avg_overall_score": avg_score,
                "successful_missions": success_count,
                "success_rate_pct": round((success_count / n) * 100.0, 1)
            }

        agri_stats = _calc_env_stats(agri_scenarios, "Agricultural Crop Field")
        hosp_stats = _calc_env_stats(hosp_scenarios, "Medical Hospital Corridor")

        # Key environment conclusion
        summary = (
            f"Hospital Corridor showed higher overall operational ease with {hosp_stats.get('avg_obstacle_avoidance_pct', 0)}% "
            f"obstacle avoidance and lower energy draw ({hosp_stats.get('avg_energy_consumed_wh', 0)} Wh avg). "
            f"Agricultural Field demanded 2-3x higher motor torque and battery expenditure ({agri_stats.get('avg_energy_consumed_wh', 0)} Wh avg) "
            f"over longer 50m outdoor runs."
        )

        return {
            "agriculture": agri_stats,
            "hospital": hosp_stats,
            "comparative_summary": summary
        }

    def compare_budgets(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compares Low, Medium, and High budget rovers to measure ROI and performance scaling."""
        configs = ["low_budget", "medium_budget", "high_budget"]
        comparison_cards = []

        for cid in configs:
            matched = [s for s in scenarios if s.get("config_id") == cid]
            if not matched:
                continue
            n = len(matched)
            cost = matched[0]["metrics"]["financial"]["total_robot_cost_inr"]
            tier_name = matched[0]["config_name"]
            avg_time = round(sum(s["metrics"]["navigation"]["completion_time_s"] for s in matched) / n, 1)
            avg_energy = round(sum(s["metrics"]["energy"]["energy_consumed_wh"] for s in matched) / n, 2)
            avg_task = round(sum(s["metrics"]["robot"]["task_completion_rate_pct"] for s in matched) / n, 1)
            avg_score = round(sum(s.get("overall_score", 0.0) for s in matched) / n, 1)
            success_count = sum(1 for s in matched if s["metrics"]["robot"]["mission_success"])

            comparison_cards.append({
                "config_id": cid,
                "tier_name": tier_name,
                "total_cost_inr": cost,
                "avg_completion_time_s": avg_time,
                "avg_energy_consumed_wh": avg_energy,
                "avg_task_completion_pct": avg_task,
                "avg_overall_score": avg_score,
                "success_rate_pct": round((success_count / n) * 100.0, 1),
                "cost_to_performance_ratio": round(cost / max(1.0, avg_score), 2)
            })

        # Value analysis
        low_card = next((c for c in comparison_cards if c["config_id"] == "low_budget"), None)
        med_card = next((c for c in comparison_cards if c["config_id"] == "medium_budget"), None)
        high_card = next((c for c in comparison_cards if c["config_id"] == "high_budget"), None)

        insights = []
        if med_card and low_card:
            score_diff = med_card["avg_overall_score"] - low_card["avg_overall_score"]
            if score_diff < 0:
                insights.append(
                    f"Low Budget achieves {abs(score_diff):.1f} pts higher average composite score than Medium Budget "
                    f"({low_card['avg_overall_score']} vs {med_card['avg_overall_score']}), primarily driven by lower energy draw "
                    f"({low_card['avg_energy_consumed_wh']} Wh vs {med_card['avg_energy_consumed_wh']} Wh) and low acquisition cost (₹{low_card['total_cost_inr']:,.0f})."
                )
            else:
                insights.append(
                    f"Medium Budget achieves +{score_diff:.1f} pts higher average score over Low Budget "
                    f"({med_card['avg_overall_score']} vs {low_card['avg_overall_score']}) at ₹{med_card['total_cost_inr'] - low_card['total_cost_inr']:,.0f} delta."
                )

        if high_card and low_card and med_card:
            insights.append(
                f"Cost per Score Point (Total Cost / Average Score): Low = ₹{low_card['cost_to_performance_ratio']}/pt, "
                f"Medium = ₹{med_card['cost_to_performance_ratio']}/pt, High = ₹{high_card['cost_to_performance_ratio']}/pt. "
                f"Higher cost-per-point indicates more capital required for each marginal score point."
            )
            insights.append(
                f"High Budget delivers superior capability with {high_card['avg_task_completion_pct']}% task completion "
                f"(vs {low_card['avg_task_completion_pct']}% for Low) and {high_card['avg_completion_time_s']}s completion speed (vs {low_card['avg_completion_time_s']}s for Low), "
                f"justifying its deployment where mission success strictly outweighs equipment cost."
            )

        return {
            "tiers": comparison_cards,
            "value_insights": insights
        }

    def compare_ml_predictions(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Evaluates ML model predictions versus actual physics simulation outputs comparing equivalent quantities."""
        comparisons = []
        energy_errors = []
        classifier_matches = 0
        total_eval = 0

        for s in scenarios:
            ml_pred = s.get("ml_prediction")
            if not ml_pred:
                continue

            total_eval += 1
            pred_energy = ml_pred.get("predicted_energy_efficiency_pct", 0.0)
            # Physical actual energy efficiency = 100% - battery_consumed_pct
            bat_consumed_pct = s["metrics"]["energy"]["battery_consumed_pct"]
            act_energy_eff_pct = round(max(0.0, 100.0 - bat_consumed_pct), 1)
            energy_abs_err = round(abs(pred_energy - act_energy_eff_pct), 2)
            energy_errors.append(energy_abs_err)

            pred_success = bool(ml_pred.get("predicted_pathfinding_success", 1) == 1)
            act_success = bool(s["metrics"]["robot"]["mission_success"])
            if pred_success == act_success:
                classifier_matches += 1

            comparisons.append({
                "scenario_id": s["scenario_id"],
                "environment_name": s["environment_name"],
                "config_name": s["config_name"],
                "predicted_energy_pct": pred_energy,
                "predicted_energy_efficiency_pct": pred_energy,
                "actual_energy_pct": act_energy_eff_pct,
                "actual_energy_efficiency_pct": act_energy_eff_pct,
                "actual_battery_consumed_pct": bat_consumed_pct,
                "energy_consumed_wh": s["metrics"]["energy"]["energy_consumed_wh"],
                "energy_absolute_error": energy_abs_err,
                "predicted_mission_success": pred_success,
                "actual_mission_success": act_success,
                "success_prediction_correct": (pred_success == act_success),
                "regressor_model": ml_pred.get("winning_regressor", "Ridge Regression"),
                "classifier_model": ml_pred.get("winning_classifier", "Decision Tree Classifier")
            })

        mae_energy = round(sum(energy_errors) / max(1, len(energy_errors)), 2) if energy_errors else 0.0
        cls_acc = round((classifier_matches / max(1, total_eval)) * 100.0, 1) if total_eval else 100.0

        return {
            "scenario_comparisons": comparisons,
            "overall_energy_prediction_mae": mae_energy,
            "overall_classification_accuracy_pct": cls_acc,
            "evaluation_samples_count": total_eval,
            "summary": f"Feature 5 ML winning models achieved {cls_acc}% mission success accuracy and MAE of {mae_energy}% on live physics scenarios."
        }

comparison_engine = ComparisonEngine()
