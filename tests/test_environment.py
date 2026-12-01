from backend.models.schemas import CustomEnvironmentInput
from backend.environment.generator import environment_generator

def test_custom_environment_generation_from_prompt():
    inp = CustomEnvironmentInput(
        prompt_text="Create an environment representing a warehouse with narrow aisles, 20 obstacles and low lighting."
    )
    env = environment_generator.generate_custom_environment(inp)
    assert env.obstacle_count == 20
    assert env.obstacle_density == "high"
    assert env.lighting == "low_dim"
    assert env.navigation_difficulty >= 7.0

def test_custom_environment_structured_input():
    inp = CustomEnvironmentInput(
        name="Hospital Isolation Ward",
        size_sq_m=120,
        obstacle_count=10,
        obstacle_density="low",
        terrain_type="linoleum",
        temperature_c=22
    )
    env = environment_generator.generate_custom_environment(inp)
    assert env.name == "Hospital Isolation Ward"
    assert env.size_sq_m == 120
    assert env.obstacle_count == 10
