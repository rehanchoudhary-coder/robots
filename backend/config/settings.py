import os

class Settings:
    PROJECT_NAME: str = "Robosim - Budget Based Robot Simulator Using ML & Webots"
    VERSION: str = "4.0.0"

    API_PREFIX: str = "/api"
    
    # Paths
    BASE_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    COMPONENTS_FILE: str = os.path.join(DATA_DIR, "components", "components.json")
    ENVIRONMENTS_FILE: str = os.path.join(DATA_DIR, "environments", "environments.json")
    
    # LLM Settings
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    
    # Default Simulation Weights
    WEIGHT_TASK_COMPLETION: float = 0.30
    WEIGHT_NAVIGATION: float = 0.25
    WEIGHT_OBSTACLE_AVOIDANCE: float = 0.20
    WEIGHT_BATTERY_EFFICIENCY: float = 0.15
    WEIGHT_SPEED: float = 0.10

settings = Settings()
