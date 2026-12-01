from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

# ── Component Models ─────────────────────────────────────────────────────────

class ComponentItem(BaseModel):
    id: str
    name: str
    category: str
    price: float
    voltage: str
    power_consumption_mw: float
    performance_rating: float
    specs: Dict[str, Any]
    compatible_components: List[str] = []
    suitable_environments: List[str] = []
    suitable_applications: List[str] = []
    description: str
    weight_g: float = 50.0
    manufacturer: Optional[str] = "Standard"
    part_number: Optional[str] = ""
    datasheet_url: Optional[str] = ""
    official_portal_url: Optional[str] = ""
    datasheet_verified: Optional[bool] = True
    key_datasheet_parameters: Optional[Dict[str, Any]] = {}

class ComponentSelectionReason(BaseModel):
    component: ComponentItem
    selection_reason: str
    compatibility_status: str
    alternatives: List[ComponentItem] = []

class RobotRequirementsInput(BaseModel):
    budget: float = Field(..., gt=0, description="Target budget in INR")
    purpose: str = Field(default="Inspection Rover", description="Robot use case/purpose")
    environment_id: str = Field(default="warehouse", description="Selected environment ID")
    required_tasks: List[str] = Field(default=["obstacle_avoidance", "payload_transport"])
    mobility_type: str = Field(default="wheeled", description="wheeled | tracked | omnidirectional | articulated_arm")
    payload_kg: float = Field(default=2.0, ge=0)
    required_sensors: List[str] = Field(default=["ultrasonic", "camera"])
    operating_conditions: str = Field(default="normal")

class RecommendationResponse(BaseModel):
    selected_components: List[ComponentItem]
    component_reasons: List[ComponentSelectionReason]
    total_cost: float
    budget_remaining: float
    budget: float
    total_weight_kg: float
    total_power_mw: float
    compatibility_warnings: List[str] = []
    robot_summary: str
    validation_report: Optional[Dict[str, Any]] = None
    block_diagram: Optional[Dict[str, Any]] = None

# ── Environment Models ───────────────────────────────────────────────────────

class EnvironmentItem(BaseModel):
    id: str
    name: str
    description: str
    type: str
    size_sq_m: float
    obstacle_count: int
    obstacle_density: str
    terrain_type: str
    lighting: str
    temperature_c: float
    navigation_difficulty: float
    required_tasks: List[str]
    icon: str = "🌐"
    color: str = "#4F9C8F"
    predefined_waypoints: Optional[List[Dict[str, Any]]] = []

class CustomEnvironmentInput(BaseModel):
    prompt_text: Optional[str] = None
    name: Optional[str] = "Custom Environment"
    type: str = "custom"
    size_sq_m: float = 200
    obstacle_count: int = 15
    obstacle_density: str = "medium"
    terrain_type: str = "flat_concrete"
    lighting: str = "moderate"
    temperature_c: float = 25
    navigation_difficulty: float = 5.0
    required_task: str = "obstacle_avoidance"

# ── Simulation Models ────────────────────────────────────────────────────────

class SimulationWeights(BaseModel):
    weight_task_completion: float = 0.30
    weight_navigation: float = 0.25
    weight_obstacle_avoidance: float = 0.20
    weight_battery_efficiency: float = 0.15
    weight_speed: float = 0.10

class SimulationRequest(BaseModel):
    components: List[ComponentItem]
    environment: EnvironmentItem
    tasks: List[str] = ["obstacle_avoidance"]
    weights: Optional[SimulationWeights] = None
    start_point: Optional[List[int]] = None
    goal_point: Optional[List[int]] = None

class SimulationResult(BaseModel):
    distance_travelled_m: float
    obstacles_encountered: int
    obstacles_avoided: int
    task_completion_rate_pct: float
    battery_consumed_pct: float
    estimated_operating_time_mins: float
    average_speed_kmh: float
    navigation_success_rate_pct: float
    sensor_performance_pct: float
    overall_performance_score: float
    metrics_breakdown: Dict[str, float]
    simple_explanation: str
    chart_data: List[Dict[str, Any]]
    planned_path: Optional[List[List[int]]] = None
    path_length_m: Optional[float] = None
    validation_report: Optional[Dict[str, Any]] = None

# ── LLM Explainer Models ─────────────────────────────────────────────────────

class LLMExplanationRequest(BaseModel):
    component_id: str
    robot_purpose: str = "Inspection Rover"
    environment_name: str = "Warehouse"

class LLMExplanationResponse(BaseModel):
    component_id: str
    component_name: str
    what_it_does: str
    why_required: str
    important_specs: str
    why_selected_for_this_robot: str
    performance_impact: str
    possible_alternatives: List[str]

# ── Comparison Models ────────────────────────────────────────────────────────

class RobotConfigForComparison(BaseModel):
    name: str = "Robot Config"
    components: List[ComponentItem]
    environment: EnvironmentItem

class ComparisonRequest(BaseModel):
    robot_a: RobotConfigForComparison
    robot_b: RobotConfigForComparison

class ComparisonResult(BaseModel):
    cost_comparison: Dict[str, float]
    speed_comparison: Dict[str, float]
    battery_life_comparison: Dict[str, float]
    navigation_score_comparison: Dict[str, float]
    task_completion_comparison: Dict[str, float]
    overall_score_comparison: Dict[str, float]
    winner: str
    recommendation_summary: str
    detailed_tradeoffs: List[str]
