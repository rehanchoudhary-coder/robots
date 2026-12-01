const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export interface ComponentItem {
  id: string;
  name: string;
  category: string;
  price: number;
  voltage: string;
  power_consumption_mw: number;
  performance_rating: number;
  specs: Record<string, any>;
  compatible_components: string[];
  suitable_environments: string[];
  suitable_applications: string[];
  description: string;
  weight_g: number;
  manufacturer?: string;
  part_number?: string;
  datasheet_url?: string;
  official_portal_url?: string;
  datasheet_verified?: boolean;
  key_datasheet_parameters?: Record<string, any>;
}

export interface SelectionReason {
  component: ComponentItem;
  selection_reason: string;
  compatibility_status: string;
  alternatives: ComponentItem[];
}

export interface ValidationCheck {
  name: string;
  passed: boolean;
  severity: 'INFO' | 'WARNING' | 'ERROR';
  message: string;
}

export interface ValidationReport {
  status: 'PASSED' | 'WARNING' | 'FAILED';
  total_checks: number;
  passed_checks: number;
  failed_checks: number;
  warning_checks: number;
  checks: ValidationCheck[];
  errors?: string[];
  warnings?: string[];
  summary: string;
}

export interface BlockDiagramNode {
  id: string;
  name: string;
  category: string;
  voltage: string;
  power_mw: number;
  manufacturer: string;
  part_number: string;
}

export interface BlockDiagramEdge {
  source: string;
  target: string;
  type: string;
  label: string;
  color: string;
}

export interface BlockDiagramSubsystem {
  id: string;
  name: string;
  color: string;
  icon: string;
  description?: string;
  components: BlockDiagramNode[];
}

export interface BlockDiagramMissingSubsystem {
  subsystem_id: string;
  name: string;
  severity: 'ERROR' | 'WARNING';
  message: string;
}

export interface BlockDiagramIncompatibleConnection {
  source: string;
  target: string;
  type: string;
  severity: 'ERROR' | 'WARNING';
  message: string;
}

export interface BlockDiagramFlowSummary {
  power_rails: number;
  pwm_control: number;
  sensor_data: number;
  telemetry_rf: number;
  mechanical: number;
}

export interface BlockDiagram {
  total_nodes: number;
  total_edges: number;
  subsystems: Record<string, BlockDiagramSubsystem>;
  all_subsystems_template?: Record<string, BlockDiagramSubsystem>;
  nodes: BlockDiagramNode[];
  edges: BlockDiagramEdge[];
  missing_subsystems?: BlockDiagramMissingSubsystem[];
  disconnected_components?: string[];
  incompatible_connections?: BlockDiagramIncompatibleConnection[];
  flow_summary?: BlockDiagramFlowSummary;
  validation_status?: 'PASSED' | 'WARNING' | 'FAILED';
  architecture_summary: string;
}

export interface WaypointItem {
  id: string;
  name: string;
  x: number;
  y: number;
  description?: string;
}

export interface RecommendationResponse {
  selected_components: ComponentItem[];
  component_reasons: SelectionReason[];
  total_cost: number;
  budget_remaining: number;
  budget: number;
  total_weight_kg: number;
  total_power_mw: number;
  compatibility_warnings: string[];
  robot_summary: string;
  validation_report?: ValidationReport;
  block_diagram?: BlockDiagram;
}

export interface EnvironmentItem {
  id: string;
  name: string;
  description: string;
  type: string;
  width_m?: number;
  length_m?: number;
  size_sq_m: number;
  surface_friction?: number;
  obstacle_count: number;
  obstacle_density: string;
  terrain_type: string;
  lighting: string;
  temperature_c: number;
  navigation_difficulty: number;
  required_tasks: string[];
  icon: string;
  color: string;
  predefined_waypoints?: WaypointItem[];
}

export interface SimulationResult {
  distance_travelled_m: number;
  obstacles_encountered: number;
  obstacles_avoided: number;
  task_completion_rate_pct: number;
  battery_consumed_pct: number;
  estimated_operating_time_mins: number;
  average_speed_kmh: number;
  navigation_success_rate_pct: number;
  sensor_performance_pct: number;
  overall_performance_score: number;
  metrics_breakdown: Record<string, number>;
  simple_explanation: string;
  chart_data: Array<{ metric: string; value: number; color: string }>;
  planned_path?: number[][];
  path_length_m?: number;
  validation_report?: ValidationReport;
}

export interface LLMExplanationResponse {
  component_id: string;
  component_name: string;
  what_it_does: string;
  why_required: string;
  important_specs: string;
  why_selected_for_this_robot: string;
  performance_impact: string;
  possible_alternatives: string[];
}

export async function fetchHealth() {
  try {
    const res = await fetch(`${API_BASE_URL}/health`);
    if (!res.ok) throw new Error('Backend offline');
    return await res.json();
  } catch (e) {
    return { status: 'offline' };
  }
}

export async function recommendRobot(payload: any): Promise<RecommendationResponse> {
  const res = await fetch(`${API_BASE_URL}/recommend`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Recommendation API failed');
  return await res.json();
}

export async function fetchEnvironments(): Promise<EnvironmentItem[]> {
  const res = await fetch(`${API_BASE_URL}/environments`);
  if (!res.ok) throw new Error('Fetch environments failed');
  return await res.json();
}

export async function fetchComponents(category?: string): Promise<ComponentItem[]> {
  const url = category ? `${API_BASE_URL}/components?category=${category}` : `${API_BASE_URL}/components`;
  const res = await fetch(url);
  if (!res.ok) throw new Error('Fetch components failed');
  return await res.json();
}

export async function createCustomEnvironment(payload: any): Promise<EnvironmentItem> {
  const res = await fetch(`${API_BASE_URL}/environment/custom`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Custom environment API failed');
  return await res.json();
}

export async function runSimulationApi(payload: any): Promise<SimulationResult> {
  const res = await fetch(`${API_BASE_URL}/simulate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Simulation API failed');
  return await res.json();
}

export async function explainComponentApi(payload: any): Promise<LLMExplanationResponse> {
  const res = await fetch(`${API_BASE_URL}/explain-component`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Explain Component API failed');
  return await res.json();
}

export interface WebotsStatus {
  installed: boolean;
  executable_path: string | null;
  version: string;
  active_mode: string;
  project_files_ready: {
    world_file: boolean;
    proto_file: boolean;
    controller_file: boolean;
  };
  installation_guide: {
    download_url: string;
    docs_url: string;
    instructions: string[];
  };
}

export async function fetchWebotsStatus(): Promise<WebotsStatus> {
  try {
    const res = await fetch(`${API_BASE_URL}/webots/status`);
    if (!res.ok) throw new Error('Webots status endpoint failed');
    return await res.json();
  } catch (e) {
    return {
      installed: false,
      executable_path: null,
      version: 'Not Detected',
      active_mode: 'Webots WebGL High-Fidelity Physics Engine',
      project_files_ready: {
        world_file: true,
        proto_file: true,
        controller_file: true,
      },
      installation_guide: {
        download_url: 'https://cyberbotics.com/#download',
        docs_url: 'https://cyberbotics.com/doc/guide/getting-started-with-webots',
        instructions: [
          'Download Webots R2023b or later from official Cyberbotics website.',
          'Install to standard location (e.g. C:\\Program Files\\Webots).',
          'Launch webots_project/worlds/budget_robot_arena.wbt directly in Webots GUI.'
        ],
      },
    };
  }
}

export async function generateWebotsWorldApi(environment_id: string, components: any[]) {
  try {
    const res = await fetch(`${API_BASE_URL}/webots/generate-world`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ environment_id, components }),
    });
    return await res.json();
  } catch (e) {
    return { status: 'fallback', world_definition: '' };
  }
}

export function getWebotsProjectDownloadUrl(): string {
  return `${API_BASE_URL}/webots/download-project`;
}

/* ══════════════════════════════════════════════════════════════════════════════
   NEW MONTHLY REVIEW API CLIENT METHODS
   ══════════════════════════════════════════════════════════════════════════════ */

export interface DatasheetReference {
  id: string;
  name: string;
  category: string;
  manufacturer: string;
  part_number: string;
  datasheet_url: string;
  datasheet_verified: boolean;
  datasheet_status?: 'VERIFIED' | 'UNAVAILABLE' | 'NOT_FOUND';
  documentation_type?: string;
  key_datasheet_parameters: Record<string, any>;
  voltage: string;
  power_consumption_mw: number;
  estimated_current_ma?: number | null;
  weight_g: number;
  specs?: Record<string, any>;
  description?: string;
  message?: string;
}

export interface MLModelBenchmark {
  model_name: string;
  accuracy_pct?: number;
  precision_pct?: number;
  recall_pct?: number;
  f1_score?: number;
  mae?: number;
  mse?: number;
  rmse?: number;
  r2_score?: number;
  requires_scaling?: boolean;
  is_best: boolean;
}

export interface MLBestClassifierDetails {
  algorithm_name: string;
  validation_f1: number;
  test_accuracy_pct: number;
  test_precision_pct: number;
  test_recall_pct: number;
  test_f1_score: number;
  confusion_matrix: {
    tn: number;
    fp: number;
    fn: number;
    tp: number;
    matrix: number[][];
  };
  sample_predictions: Array<{
    sample_index: number;
    actual: number;
    predicted: number;
    actual_label: string;
    predicted_label: string;
    correct: boolean;
  }>;
  generalization_summary: string;
}

export interface MLBestRegressorDetails {
  algorithm_name: string;
  validation_r2: number;
  test_r2_score: number;
  test_mae: number;
  test_rmse: number;
  test_mse: number;
  sample_predictions: Array<{
    sample_index: number;
    actual: number;
    predicted: number;
    absolute_error: number;
  }>;
  generalization_summary: string;
}

export interface MLEvaluationResponse {
  dataset_info: {
    name: string;
    file_path: string;
    total_samples: number;
    train_samples: number;
    val_samples?: number;
    test_samples: number;
    features_count: number;
    feature_names: string[];
    data_integrity?: string;
  };
  classification: {
    target_variable: string;
    task_type: string;
    selection_criterion?: string;
    best_model: string;
    best_metric: string;
    models: MLModelBenchmark[];
    conclusion: string;
    best_model_details?: MLBestClassifierDetails;
  };
  regression: {
    target_variable: string;
    task_type: string;
    selection_criterion?: string;
    best_model: string;
    best_metric: string;
    models: MLModelBenchmark[];
    conclusion: string;
    best_model_details?: MLBestRegressorDetails;
  };
  model_training_status?: string;
  saved_model_paths?: Record<string, string>;
}

export interface MLPredictionResponse {
  predicted_energy_efficiency_pct: number;
  predicted_pathfinding_success: number;
  predicted_success_label: string;
  success_probability_pct: number;
  winning_regressor: string;
  winning_classifier: string;
  input_features_vector: Record<string, number>;
}

export interface ExperimentScenario {
  experiment_id: string;
  config_id: string;
  config_name: string;
  environment_id: string;
  environment_name: string;
  cost: number;
  distance_m: number;
  obstacles_avoided_pct: number;
  battery_consumed_pct: number;
  runtime_mins: number;
  task_completion_pct: number;
  overall_score: number;
  validation_status: string;
  suitability_score: number;
}

export interface PipelineNavigationMetrics {
  planned_path_length_m: number;
  actual_distance_m: number;
  completion_time_s: number;
  navigation_success: boolean;
  obstacle_collision_count: number;
  path_efficiency_pct: number;
  pathfinding_time_ms: number;
}

export interface PipelineEnergyMetrics {
  energy_consumed_wh: number;
  battery_capacity_wh: number;
  battery_consumed_pct: number;
  remaining_battery_pct: number;
  power_consumption_w: number;
}

export interface PipelineRobotMetrics {
  robot_speed_mps: number;
  payload_capacity_kg: number;
  sensor_range_m: number;
  obstacles_avoided: number;
  obstacles_encountered: number;
  obstacle_avoidance_rate_pct: number;
  task_completion_rate_pct: number;
  mission_success: boolean;
}

export interface PipelineFinancialMetrics {
  total_robot_cost_inr: number;
  target_budget_inr: number;
  cost_per_mission_inr: number;
  energy_cost_inr: number;
}

export interface PipelineMetrics {
  navigation: PipelineNavigationMetrics;
  energy: PipelineEnergyMetrics;
  robot: PipelineRobotMetrics;
  financial: PipelineFinancialMetrics;
}

export interface PipelineScores {
  overall_score: number;
  navigation_score: number;
  energy_score: number;
  mission_success_score: number;
  obstacle_avoidance_score: number;
  cost_efficiency_score: number;
  weights_applied: Record<string, number>;
}

export interface PipelineMLPrediction {
  predicted_energy_efficiency_pct: number;
  predicted_pathfinding_success: number;
  predicted_success_label: string;
  success_probability_pct: number;
  winning_regressor: string;
  winning_classifier: string;
  input_features_vector: Record<string, number>;
}

export interface ScenarioDetail {
  scenario_id: string;
  status: 'PENDING' | 'RUNNING' | 'COMPLETED' | 'FAILED';
  environment_id: string;
  environment_name: string;
  config_id: string;
  config_name: string;
  start_coord: [number, number];
  goal_coord: [number, number];
  planned_path: number[][];
  pathfinding_summary: {
    path_length_m: number;
    waypoints_visited: number;
    computation_time_ms: number;
  };
  validation: {
    component_validation: any;
    input_validation: any;
    output_validation: any;
    overall_validation_status: string;
  };
  block_diagram_summary: {
    total_nodes: number;
    total_edges: number;
    subsystems: string[];
  };
  datasheets_count: number;
  metrics: PipelineMetrics;
  ml_prediction: PipelineMLPrediction | null;
  execution_duration_s: number;
  overall_score?: number;
  scores?: PipelineScores;
  error?: string | null;
}

export interface PipelineLeaders {
  best_overall_scenario?: {
    scenario_id: string;
    environment_id: string;
    config_id: string;
    score: number;
    summary: string;
  };
  most_cost_effective_scenario?: {
    scenario_id: string;
    environment_id: string;
    config_id: string;
    cost_inr: number;
    score: number;
    summary: string;
  };
  most_energy_efficient_scenario?: {
    scenario_id: string;
    environment_id: string;
    config_id: string;
    energy_consumed_wh: number;
    summary: string;
  };
  best_performing_environment?: {
    environment_id: string;
    average_score: number;
  };
  best_performing_budget_configuration?: {
    config_id: string;
    average_score: number;
  };
}

export interface IntegratedPipelineResponse {
  run_id?: string;
  pipeline_status: string;
  total_execution_time_s?: number;
  environments: {
    agriculture: {
      info: EnvironmentItem;
      selected_start: [number, number];
      selected_goal: [number, number];
      path_length_m: number;
      planned_path: number[][];
    };
    hospital: {
      info: EnvironmentItem;
      selected_start: [number, number];
      selected_goal: [number, number];
      path_length_m: number;
      planned_path: number[][];
    };
  };
  configurations: Record<string, {
    config_id: string;
    tier: string;
    total_cost: number;
    target_budget: number;
    components_count: number;
    validation: ValidationReport;
    block_diagram: BlockDiagram;
    datasheet_references: DatasheetReference[];
    suitability_agriculture: number;
    suitability_hospital: number;
  }>;
  experimental_matrix: ExperimentScenario[];
  six_scenarios?: ScenarioDetail[];
  scenario_leaders?: PipelineLeaders;
  comparisons?: {
    environment_comparison?: any;
    budget_comparison?: any;
    ml_prediction_comparison?: any;
  };
  ml_evaluation: MLEvaluationResponse;
  recommendations: {
    agriculture_optimal: string;
    agriculture_config_name?: string;
    agriculture_score?: number;
    agriculture_task_completion_pct?: number;
    agriculture_summary: string;
    hospital_optimal: string;
    hospital_config_name?: string;
    hospital_score?: number;
    hospital_task_completion_pct?: number;
    hospital_summary: string;
    overall_winner_scenario_id?: string;
    overall_winner_score?: number;
    overall_winner_config_name?: string;
  };
}

export async function fetchDatasheets(): Promise<DatasheetReference[]> {
  const res = await fetch(`${API_BASE_URL}/datasheets`);
  if (!res.ok) throw new Error('Failed to fetch datasheets');
  return await res.json();
}

export async function fetchComponentDatasheet(compId: string): Promise<DatasheetReference> {
  const res = await fetch(`${API_BASE_URL}/datasheets/${encodeURIComponent(compId)}`);
  if (!res.ok) throw new Error(`Failed to fetch datasheet for component '${compId}'`);
  return await res.json();
}

export async function fetchConfigurationDatasheets(components: (string | ComponentItem)[]): Promise<DatasheetReference[]> {
  const res = await fetch(`${API_BASE_URL}/datasheets/configuration`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ components }),
  });
  if (!res.ok) throw new Error('Failed to fetch configuration datasheets');
  return await res.json();
}

export async function fetchEnvironmentWaypoints(envId: string): Promise<{ environment_id: string; waypoints: WaypointItem[] }> {
  const res = await fetch(`${API_BASE_URL}/environments/${envId}/waypoints`);
  if (!res.ok) throw new Error('Failed to fetch waypoints');
  return await res.json();
}

export async function fetchMLEvaluation(forceRetrain: boolean = false): Promise<MLEvaluationResponse> {
  const url = forceRetrain ? `${API_BASE_URL}/ml/evaluation?force_retrain=true` : `${API_BASE_URL}/ml/evaluation`;
  const res = await fetch(url);
  if (!res.ok) throw new Error('Failed to fetch ML evaluation');
  return await res.json();
}

export async function retrainAndSelectBestModelsApi(): Promise<MLEvaluationResponse> {
  const res = await fetch(`${API_BASE_URL}/ml/retrain`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  });
  if (!res.ok) throw new Error('Failed to retrain and select best ML models');
  return await res.json();
}

export async function predictWithBestModelApi(payload?: any): Promise<MLPredictionResponse> {
  const res = await fetch(`${API_BASE_URL}/ml/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload || {}),
  });
  if (!res.ok) throw new Error('Failed to predict with best ML models');
  return await res.json();
}

export async function fetchPipelinePresets(): Promise<any> {
  const res = await fetch(`${API_BASE_URL}/pipeline/presets`);
  if (!res.ok) throw new Error('Failed to fetch pipeline presets');
  return await res.json();
}

export async function runIntegratedPipelineApi(payload?: any): Promise<IntegratedPipelineResponse> {
  const res = await fetch(`${API_BASE_URL}/pipeline/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload || {}),
  });
  if (!res.ok) throw new Error('Failed to run integrated pipeline');
  return await res.json();
}

export async function fetchPipelineStatus(): Promise<any> {
  const res = await fetch(`${API_BASE_URL}/pipeline/status`);
  if (!res.ok) throw new Error('Failed to fetch pipeline status');
  return await res.json();
}

export async function fetchPipelineResults(): Promise<any> {
  const res = await fetch(`${API_BASE_URL}/pipeline/results`);
  if (!res.ok) throw new Error('Failed to fetch pipeline results');
  return await res.json();
}

export async function fetchPipelineComparison(): Promise<any> {
  const res = await fetch(`${API_BASE_URL}/pipeline/comparison`);
  if (!res.ok) throw new Error('Failed to fetch pipeline comparison');
  return await res.json();
}

export async function fetchPipelineSummary(): Promise<any> {
  const res = await fetch(`${API_BASE_URL}/pipeline/summary`);
  if (!res.ok) throw new Error('Failed to fetch pipeline summary');
  return await res.json();
}

export async function runIndividualScenarioApi(scenarioId: string, payload?: any): Promise<ScenarioDetail> {
  const res = await fetch(`${API_BASE_URL}/pipeline/run/${encodeURIComponent(scenarioId)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload || {}),
  });
  if (!res.ok) throw new Error(`Failed to run scenario ${scenarioId}`);
  return await res.json();
}

export async function retryPipelineScenarioApi(scenarioId: string): Promise<ScenarioDetail> {
  const res = await fetch(`${API_BASE_URL}/pipeline/retry/${encodeURIComponent(scenarioId)}`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error(`Failed to retry scenario ${scenarioId}`);
  return await res.json();
}

export async function validateComponentsApi(components: ComponentItem[], budget: number, purpose: string, payload_kg: number): Promise<ValidationReport> {
  const res = await fetch(`${API_BASE_URL}/validate/components`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ components, budget, purpose, payload_kg }),
  });
  if (!res.ok) throw new Error('Component validation API failed');
  return await res.json();
}

export async function validateSimulationInputApi(payload: any): Promise<ValidationReport> {
  const res = await fetch(`${API_BASE_URL}/validate/simulation-input`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Simulation input validation API failed');
  return await res.json();
}

export async function validateSimulationResultApi(simulation_result: any, environment?: any): Promise<ValidationReport> {
  const res = await fetch(`${API_BASE_URL}/validate/simulation`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ simulation_result, environment }),
  });
  if (!res.ok) throw new Error('Simulation validation API failed');
  return await res.json();
}

export async function fetchBlockDiagramApi(components: ComponentItem[]): Promise<BlockDiagram> {
  const res = await fetch(`${API_BASE_URL}/analytics/diagram`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ components }),
  });
  if (!res.ok) throw new Error('Block diagram API failed');
  return await res.json();
}


