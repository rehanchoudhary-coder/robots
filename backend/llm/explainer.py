import json
import urllib.request
from backend.config.settings import settings
from backend.database.repository import repository
from backend.models.schemas import LLMExplanationRequest, LLMExplanationResponse

class LLMComponentExplainer:
    def explain_component(self, req: LLMExplanationRequest) -> LLMExplanationResponse:
        comp = repository.get_component_by_id(req.component_id)
        if not comp:
            # Fallback mock component if ID not found directly
            comp_name = req.component_id.replace("-", " ").title()
            comp_cat = "robotics component"
            comp_desc = "Essential robotics hardware module."
            comp_specs = "Standard electrical operating specifications."
            comp_price = 1000.0
        else:
            comp_name = comp.name
            comp_cat = comp.category.replace("_", " ").title()
            comp_desc = comp.description
            comp_specs = ", ".join([f"{k}: {v}" for k, v in comp.specs.items()])
            comp_price = comp.price

        # Check if Groq API key is present
        api_key = settings.GROQ_API_KEY.strip()
        if api_key:
            try:
                system_prompt = (
                    "You are a robotics professor explaining hardware components for an undergraduate engineering major project. "
                    "Respond with a valid JSON object matching this schema:\n"
                    "{\n"
                    '  "what_it_does": "Short sentence explaining core function.",\n'
                    '  "why_required": "Why this robot needs it.",\n'
                    '  "important_specs": "Key technical specs.",\n'
                    '  "why_selected_for_this_robot": "Why selected for budget/purpose.",\n'
                    '  "performance_impact": "How it impacts accuracy, speed, or power.",\n'
                    '  "possible_alternatives": ["Alt Component 1", "Alt Component 2"]\n'
                    "}"
                )

                user_prompt = (
                    f"Explain component '{comp_name}' ({comp_cat}) for a robot designed for '{req.robot_purpose}' "
                    f"operating in '{req.environment_name}'. Description: {comp_desc}. Specs: {comp_specs}. Price: ₹{comp_price:,.0f}."
                )

                payload = json.dumps({
                    "model": settings.GROQ_MODEL,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.3,
                    "response_format": {"type": "json_object"}
                }).encode('utf-8')

                http_req = urllib.request.Request(
                    "https://api.groq.com/openai/v1/chat/completions",
                    data=payload,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    method="POST"
                )

                with urllib.request.urlopen(http_req, timeout=5) as response:
                    res_body = json.loads(response.read().decode('utf-8'))
                    content_str = res_body['choices'][0]['message']['content']
                    parsed = json.loads(content_str)
                    
                    return LLMExplanationResponse(
                        component_id=req.component_id,
                        component_name=comp_name,
                        what_it_does=parsed.get("what_it_does", comp_desc),
                        why_required=parsed.get("why_required", f"Required to handle {comp_cat.lower()} tasks for {req.robot_purpose}."),
                        important_specs=parsed.get("important_specs", comp_specs),
                        why_selected_for_this_robot=parsed.get("why_selected_for_this_robot", f"Selected because it balances ₹{comp_price:,.0f} price with high reliability."),
                        performance_impact=parsed.get("performance_impact", f"Improves {req.robot_purpose} operational efficiency."),
                        possible_alternatives=parsed.get("possible_alternatives", ["Standard Alternative Module", "Upgrade Variant"])
                    )
            except Exception as e:
                print(f"[LLM Explainer Note] Groq API call failed or timed out ({e}). Using deterministic template explainer.")

        # Reusable Dynamic Template Fallback
        what_it_does = f"{comp_name} is used for {comp_desc.lower()}."
        why_required = f"Essential {comp_cat.lower()} module required to execute {req.robot_purpose} operations in {req.environment_name} environment."
        important_specs = f"Operates at {comp_specs}."
        why_selected = f"Selected because it provides high performance (Rating {comp.performance_rating if comp else 4.0}/5) at an affordable cost of ₹{comp_price:,.0f}, maintaining total build within budget."
        perf_impact = f"Directly optimizes navigation accuracy, power efficiency, and hardware stability during terrain simulation."
        alts = [f"Alternative {comp_cat} Option A", f"Alternative {comp_cat} Option B"]
        if comp and comp.compatible_components:
            alts = [c.replace("-", " ").title() for c in comp.compatible_components[:2]]

        return LLMExplanationResponse(
            component_id=req.component_id,
            component_name=comp_name,
            what_it_does=what_it_does,
            why_required=why_required,
            important_specs=important_specs,
            why_selected_for_this_robot=why_selected,
            performance_impact=perf_impact,
            possible_alternatives=alts
        )

llm_explainer = LLMComponentExplainer()
