import re
from typing import Dict, Any
from backend.database.repository import repository
from backend.models.schemas import CustomEnvironmentInput, EnvironmentItem

class EnvironmentGenerator:
    def generate_custom_environment(self, input_data: CustomEnvironmentInput) -> EnvironmentItem:
        # If natural language prompt is provided, parse requirements dynamically
        prompt = (input_data.prompt_text or "").lower()
        
        name = input_data.name or "Custom Simulation Terrain"
        env_type = input_data.type
        size_sq_m = input_data.size_sq_m
        obstacle_count = input_data.obstacle_count
        density = input_data.obstacle_density
        terrain = input_data.terrain_type
        lighting = input_data.lighting
        temp_c = input_data.temperature_c
        diff = input_data.navigation_difficulty
        task = input_data.required_task

        if prompt:
            # Parse size
            if "small" in prompt or "room" in prompt:
                size_sq_m = 40
            elif "large" in prompt or "farm" in prompt or "field" in prompt:
                size_sq_m = 2000
            elif "warehouse" in prompt:
                size_sq_m = 600

            # Parse obstacle count & density
            obs_match = re.search(r'(\d+)\s*obstacles?', prompt)
            if obs_match:
                obstacle_count = int(obs_match.group(1))

            if "narrow" in prompt or "high" in prompt or "dense" in prompt:
                density = "high"
                diff = max(diff, 7.5)
            elif "extreme" in prompt or "hazard" in prompt:
                density = "extreme"
                diff = max(diff, 9.0)

            # Parse lighting & temperature
            if "low lighting" in prompt or "dark" in prompt or "dim" in prompt:
                lighting = "low_dim"
            elif "bright" in prompt or "sun" in prompt:
                lighting = "bright_sun"

            if "cold" in prompt or "freezing" in prompt or "mars" in prompt:
                temp_c = -20.0
            elif "hot" in prompt or "heat" in prompt:
                temp_c = 42.0

            # Parse terrain
            if "warehouse" in prompt:
                env_type = "warehouse"
                terrain = "concrete"
                name = "Custom Warehouse Facility"
            elif "hospital" in prompt:
                env_type = "hospital"
                terrain = "polished_linoleum"
                name = "Custom Medical Wing"
            elif "rough" in prompt or "gravel" in prompt or "outdoor" in prompt:
                env_type = "outdoor"
                terrain = "rocky_gravel"
                name = "Custom Rough Terrain"

        # Construct ID and Save
        slug_id = f"custom_{re.sub(r'[^a-z0-9]', '_', name.lower())}_{obstacle_count}"
        
        custom_env = EnvironmentItem(
            id=slug_id,
            name=name,
            description=f"User-generated custom environment ({density} density, {obstacle_count} obstacles, {terrain} terrain).",
            type=env_type,
            size_sq_m=size_sq_m,
            obstacle_count=obstacle_count,
            obstacle_density=density,
            terrain_type=terrain,
            lighting=lighting,
            temperature_c=temp_c,
            navigation_difficulty=min(10.0, max(1.0, diff)),
            required_tasks=[task, "obstacle_avoidance", "waypoint_navigation"],
            icon="🛠️",
            color="#A78BFA"
        )

        repository.add_environment(custom_env)
        return custom_env

environment_generator = EnvironmentGenerator()
