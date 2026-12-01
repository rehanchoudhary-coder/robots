from typing import List, Dict, Any
from backend.database.repository import repository
from backend.models.schemas import (
    RobotRequirementsInput,
    RecommendationResponse,
    ComponentItem,
    ComponentSelectionReason,
)
from backend.validation.validator import validator
from backend.analytics.diagram import block_diagram_generator

class RecommendationEngine:
    def recommend(self, req: RobotRequirementsInput) -> RecommendationResponse:
        all_components = repository.get_all_components()
        categories = [
            "microcontroller",
            "processor",
            "motors",
            "motor_driver",
            "battery",
            "sensors",
            "camera",
            "communication",
            "chassis",
            "peripherals"
        ]

        selected_components: List[ComponentItem] = []
        reasons: List[ComponentSelectionReason] = []
        compatibility_warnings: List[str] = []

        # Helper score calculator
        def score_component(comp: ComponentItem, category: str) -> float:
            score = comp.performance_rating * 20.0  # Base 20-100
            
            # Budget penalty if comp takes more than 45% of total user budget alone
            if comp.price > req.budget * 0.45:
                score -= 40.0

            # Environment suitability
            if req.environment_id in comp.suitable_environments:
                score += 25.0

            # Application suitability
            for app in comp.suitable_applications:
                if req.purpose.lower() in app.lower() or app.lower() in req.purpose.lower():
                    score += 20.0

            # Sensor matching
            if category in ["sensors", "camera"]:
                for s_req in req.required_sensors:
                    if s_req.lower() in comp.id.lower() or s_req.lower() in comp.name.lower():
                        score += 35.0

            # Mobility matching
            if category == "chassis":
                if req.mobility_type == "tracked" and "tracked" in comp.id:
                    score += 50.0
                elif req.mobility_type == "omnidirectional" and "mecanum" in comp.id:
                    score += 50.0
                elif req.mobility_type == "articulated_arm" and "arm" in comp.id:
                    score += 50.0
                elif req.mobility_type == "wheeled" and ("2wd" in comp.id or "wheeled" in comp.id.lower()):
                    score += 30.0

            # Payload demand matching
            if category in ["motors", "chassis"]:
                if req.payload_kg > 3.0 and ("Heavy" in comp.description or "Aluminum" in comp.description or "350W" in comp.name):
                    score += 30.0

            return score

        current_total_cost = 0.0

        # Primary Category Pick Loop
        for cat in categories:
            cat_comps = [c for c in all_components if c.category == cat]
            if not cat_comps:
                continue

            remaining_budget = req.budget - current_total_cost

            # Rules for skipping optional categories when budget is constrained or unnecessary:
            if cat == "processor":
                mcu_selected = any(c.category == "microcontroller" for c in selected_components)
                if mcu_selected and (req.budget < 12000 or remaining_budget < 4000):
                    continue

            if cat == "camera":
                camera_requested = any(s.lower() in ["camera", "vision", "depth"] for s in req.required_sensors)
                if not camera_requested and remaining_budget < 1500:
                    continue

            if cat == "communication":
                comm_requested = any(s.lower() in ["wifi", "bluetooth", "radio", "lora", "communication"] for s in req.required_sensors)
                if not comm_requested and remaining_budget < 1000:
                    continue

            if cat == "peripherals":
                if remaining_budget < 500:
                    continue

            # Find components in this category that fit within remaining budget
            affordable = [c for c in cat_comps if c.price <= remaining_budget]

            if affordable:
                def selection_score(c: ComponentItem) -> float:
                    raw_score = score_component(c, cat)
                    price_ratio = c.price / max(remaining_budget, 1.0)
                    if price_ratio > 0.6 and cat not in ["microcontroller", "chassis"]:
                        return raw_score - (price_ratio * 30.0)
                    return raw_score

                sorted_candidates = sorted(affordable, key=selection_score, reverse=True)
                chosen = sorted_candidates[0]
            else:
                is_essential = cat in ["microcontroller", "motors", "motor_driver", "battery", "chassis", "sensors"]
                if is_essential and not any(c.category == cat for c in selected_components):
                    chosen = min(cat_comps, key=lambda c: c.price)
                else:
                    continue

            alts = [c for c in cat_comps if c.id != chosen.id][:2]

            reason_text = f"Selected {chosen.name} (₹{chosen.price:,.0f}) for {req.purpose}. "
            if req.environment_id in chosen.suitable_environments:
                reason_text += f"Fully suitable for {req.environment_id.replace('_', ' ').title()} environment. "
            if cat in ["microcontroller", "processor"]:
                reason_text += f"Provides {chosen.specs.get('Clock Speed', chosen.specs.get('CPU', 'high speed'))} for processing task loops."
            elif cat == "motors":
                reason_text += f"Delivers {chosen.specs.get('Torque', 'high torque')} for {req.mobility_type} mobility under {req.payload_kg}kg payload."
            elif cat == "sensors":
                reason_text += f"Supports distance detection and obstacle avoidance tasks."
            elif cat == "battery":
                reason_text += f"Provides required operating voltage ({chosen.voltage}) and capacity ({chosen.specs.get('Capacity', 'stable power')})."
            else:
                reason_text += f"Matches electrical and power constraints of selected configuration."

            selected_components.append(chosen)
            current_total_cost += chosen.price

            reasons.append(ComponentSelectionReason(
                component=chosen,
                selection_reason=reason_text,
                compatibility_status="Fully Compatible",
                alternatives=alts
            ))

        # Electrical / Voltage Audit
        mcu_comp = next((c for c in selected_components if c.category in ["microcontroller", "processor"]), None)
        batt_comp = next((c for c in selected_components if c.category == "battery"), None)

        if mcu_comp and batt_comp:
            if "11.1V" in batt_comp.voltage or "14.8V" in batt_comp.voltage:
                has_buck = any("lm2596" in c.id or "Buck" in c.name for c in selected_components)
                if not has_buck:
                    buck = repository.get_component_by_id("lm2596")
                    if buck:
                        selected_components.append(buck)
                        current_total_cost += buck.price
                        reasons.append(ComponentSelectionReason(
                            component=buck,
                            selection_reason="Voltage regulator added to step down battery voltage safely for MCU logic.",
                            compatibility_status="Fully Compatible",
                            alternatives=[]
                        ))
                        compatibility_warnings.append("Added LM2596 Buck Converter to step down high battery voltage for 5V microcontroller logic.")

        # Post-process Budget Capping Enforcement
        if current_total_cost > req.budget:
            non_essential_cats = ["peripherals", "communication", "camera", "processor"]
            for ne_cat in non_essential_cats:
                if current_total_cost <= req.budget:
                    break
                comp_to_remove = next((c for c in selected_components if c.category == ne_cat), None)
                if comp_to_remove:
                    if ne_cat == "processor" and not any(c.category == "microcontroller" for c in selected_components):
                        continue
                    selected_components.remove(comp_to_remove)
                    reasons = [r for r in reasons if r.component.id != comp_to_remove.id]
                    current_total_cost -= comp_to_remove.price

        total_weight_g = sum(c.weight_g for c in selected_components)
        total_power_mw = sum(c.power_consumption_mw for c in selected_components)
        budget_remaining = req.budget - current_total_cost

        summary = (
            f"Configured a {req.mobility_type.replace('_', ' ')} robot optimized for {req.purpose} "
            f"in {req.environment_id.replace('_', ' ').title()}. Total Hardware BOM Cost: ₹{current_total_cost:,.0f} "
            f"(Budget Remaining: ₹{budget_remaining:,.0f}). Total Weight: {total_weight_g/1000:.2f} kg, Power Draw: {total_power_mw/1000:.2f} W."
        )

        validation_report = validator.validate_component_configuration(
            components=selected_components,
            budget=req.budget,
            purpose=req.purpose,
            payload_kg=req.payload_kg
        )
        block_diagram = block_diagram_generator.generate_diagram(selected_components)

        return RecommendationResponse(
            selected_components=selected_components,
            component_reasons=reasons,
            total_cost=round(current_total_cost, 2),
            budget_remaining=round(budget_remaining, 2),
            budget=req.budget,
            total_weight_kg=round(total_weight_g / 1000.0, 2),
            total_power_mw=round(total_power_mw, 2),
            compatibility_warnings=compatibility_warnings,
            robot_summary=summary,
            validation_report=validation_report,
            block_diagram=block_diagram
        )


recommendation_engine = RecommendationEngine()
