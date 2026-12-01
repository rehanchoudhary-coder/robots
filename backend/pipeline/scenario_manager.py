import os
import json
import time
import uuid
from typing import Dict, Any, List, Optional, Tuple
from backend.pipeline.configuration_manager import configuration_manager
from backend.pipeline.execution_engine import execution_engine
from backend.pipeline.scoring import performance_scorer
from backend.pipeline.comparison_engine import comparison_engine

SAVED_RUNS_DIR = os.path.join(os.path.dirname(__file__), "saved_runs")
RUNS_FILE = os.path.join(SAVED_RUNS_DIR, "pipeline_runs.json")

class ScenarioManager:
    """
    Coordinates the 6-scenario evaluation pipeline:
      Scenario 1: Agricultural Field + Low Budget
      Scenario 2: Agricultural Field + Medium Budget
      Scenario 3: Agricultural Field + High Budget
      Scenario 4: Hospital Corridor + Low Budget
      Scenario 5: Hospital Corridor + Medium Budget
      Scenario 6: Hospital Corridor + High Budget
    """

    SCENARIO_DEFINITIONS = [
        {"id": "agri_low", "environment_id": "agricultural_field", "config_id": "low_budget", "name": "Agricultural Field · Low Budget"},
        {"id": "agri_medium", "environment_id": "agricultural_field", "config_id": "medium_budget", "name": "Agricultural Field · Medium Budget"},
        {"id": "agri_high", "environment_id": "agricultural_field", "config_id": "high_budget", "name": "Agricultural Field · High Budget"},
        {"id": "hosp_low", "environment_id": "hospital", "config_id": "low_budget", "name": "Hospital Corridor · Low Budget"},
        {"id": "hosp_medium", "environment_id": "hospital", "config_id": "medium_budget", "name": "Hospital Corridor · Medium Budget"},
        {"id": "hosp_high", "environment_id": "hospital", "config_id": "high_budget", "name": "Hospital Corridor · High Budget"},
    ]

    def __init__(self):
        os.makedirs(SAVED_RUNS_DIR, exist_ok=True)
        self.active_scenarios: Dict[str, Dict[str, Any]] = {}
        self.scenario_statuses: Dict[str, str] = {s["id"]: "PENDING" for s in self.SCENARIO_DEFINITIONS}
        self.latest_pipeline_run: Optional[Dict[str, Any]] = None
        self._load_latest_run_from_disk()

    def _load_latest_run_from_disk(self):
        """Loads latest saved run if available."""
        if os.path.exists(RUNS_FILE):
            try:
                with open(RUNS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and len(data) > 0:
                        self.latest_pipeline_run = data[-1]
                        for s in self.latest_pipeline_run.get("scenarios", []):
                            self.active_scenarios[s["scenario_id"]] = s
                            self.scenario_statuses[s["scenario_id"]] = s.get("status", "COMPLETED")
            except Exception:
                pass

    def get_status(self) -> Dict[str, Any]:
        """Returns the current execution status and progress of all 6 scenarios."""
        total = len(self.SCENARIO_DEFINITIONS)
        completed = sum(1 for s in self.scenario_statuses.values() if s == "COMPLETED")
        failed = sum(1 for s in self.scenario_statuses.values() if s == "FAILED")
        running = sum(1 for s in self.scenario_statuses.values() if s == "RUNNING")
        pending = sum(1 for s in self.scenario_statuses.values() if s == "PENDING")

        progress_pct = round((completed + failed) / total * 100.0, 1) if total > 0 else 0.0

        return {
            "total_scenarios": total,
            "completed": completed,
            "failed": failed,
            "running": running,
            "pending": pending,
            "progress_pct": progress_pct,
            "statuses": self.scenario_statuses.copy(),
            "last_run_timestamp": self.latest_pipeline_run.get("timestamp") if self.latest_pipeline_run else None,
            "last_run_id": self.latest_pipeline_run.get("run_id") if self.latest_pipeline_run else None
        }

    def run_all(
        self,
        agri_start: Tuple[int, int] = (2, 2),
        agri_goal: Tuple[int, int] = (26, 16),
        hosp_start: Tuple[int, int] = (2, 2),
        hosp_goal: Tuple[int, int] = (22, 10)
    ) -> Dict[str, Any]:
        """
        Executes all six scenarios sequentially with full error isolation,
        scores performance, compares environments and budgets, and persists the run.
        """
        run_id = f"run_{int(time.time())}_{str(uuid.uuid4())[:6]}"
        start_wall_time = time.time()
        scenarios_results = []

        for item in self.SCENARIO_DEFINITIONS:
            sid = item["id"]
            self.scenario_statuses[sid] = "RUNNING"
            is_agri = item["environment_id"] == "agricultural_field"
            s_start = agri_start if is_agri else hosp_start
            s_goal = agri_goal if is_agri else hosp_goal

            res = execution_engine.execute_scenario(
                scenario_id=sid,
                env_id=item["environment_id"],
                config_id=item["config_id"],
                start_coord=s_start,
                goal_coord=s_goal
            )
            self.scenario_statuses[sid] = res["status"]
            self.active_scenarios[sid] = res
            scenarios_results.append(res)

        # Apply transparent performance scoring with normalization
        scored_scenarios = performance_scorer.score_scenarios(scenarios_results)
        leaders = performance_scorer.evaluate_leaders(scored_scenarios)

        # Comparative analytics
        env_comparison = comparison_engine.compare_environments(scored_scenarios)
        budget_comparison = comparison_engine.compare_budgets(scored_scenarios)
        ml_comparison = comparison_engine.compare_ml_predictions(scored_scenarios)

        total_exec_s = round(time.time() - start_wall_time, 2)

        run_payload = {
            "run_id": run_id,
            "timestamp": time.time(),
            "formatted_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "pipeline_status": "COMPLETED" if all(s["status"] == "COMPLETED" for s in scored_scenarios) else "PARTIALLY_COMPLETED",
            "total_execution_time_s": total_exec_s,
            "scenarios_count": len(scored_scenarios),
            "scenarios": scored_scenarios,
            "leaders": leaders,
            "comparisons": {
                "environment_comparison": env_comparison,
                "budget_comparison": budget_comparison,
                "ml_prediction_comparison": ml_comparison
            },
            "environment_settings": {
                "agriculture": {"start": list(agri_start), "goal": list(agri_goal)},
                "hospital": {"start": list(hosp_start), "goal": list(hosp_goal)}
            }
        }

        self.latest_pipeline_run = run_payload
        self._persist_run(run_payload)
        return run_payload

    def run_single(
        self,
        scenario_id: str,
        start_coord: Optional[Tuple[int, int]] = None,
        goal_coord: Optional[Tuple[int, int]] = None
    ) -> Dict[str, Any]:
        """
        Executes a single scenario by ID, updates active state, and updates the score.
        """
        spec = next((s for s in self.SCENARIO_DEFINITIONS if s["id"] == scenario_id), None)
        if not spec:
            raise ValueError(f"Invalid scenario_id '{scenario_id}'. Available: {[s['id'] for s in self.SCENARIO_DEFINITIONS]}")

        self.scenario_statuses[scenario_id] = "RUNNING"
        is_agri = spec["environment_id"] == "agricultural_field"
        s_start = start_coord or ((2, 2) if is_agri else (2, 2))
        s_goal = goal_coord or ((26, 16) if is_agri else (22, 10))

        res = execution_engine.execute_scenario(
            scenario_id=scenario_id,
            env_id=spec["environment_id"],
            config_id=spec["config_id"],
            start_coord=s_start,
            goal_coord=s_goal
        )

        self.scenario_statuses[scenario_id] = res["status"]
        self.active_scenarios[scenario_id] = res

        # Re-score all available active scenarios
        available = list(self.active_scenarios.values())
        scored = performance_scorer.score_scenarios(available)
        updated_res = next((s for s in scored if s["scenario_id"] == scenario_id), res)

        # Update latest run if exists
        if self.latest_pipeline_run:
            sc_list = self.latest_pipeline_run.get("scenarios", [])
            for idx, sc in enumerate(sc_list):
                if sc["scenario_id"] == scenario_id:
                    sc_list[idx] = updated_res
            self.latest_pipeline_run["leaders"] = performance_scorer.evaluate_leaders(sc_list)
            self._persist_run(self.latest_pipeline_run)

        return updated_res

    def retry_scenario(self, scenario_id: str) -> Dict[str, Any]:
        """Retries a failed or specific scenario."""
        return self.run_single(scenario_id)

    def get_results(self) -> Dict[str, Any]:
        """Returns the complete latest pipeline results."""
        if not self.latest_pipeline_run:
            # Run lazily on first query if no run on disk
            return self.run_all()
        return self.latest_pipeline_run

    def _persist_run(self, payload: Dict[str, Any]):
        """Persists runs into JSON log without overwriting history."""
        try:
            runs = []
            if os.path.exists(RUNS_FILE):
                try:
                    with open(RUNS_FILE, "r", encoding="utf-8") as f:
                        runs = json.load(f)
                        if not isinstance(runs, list):
                            runs = [runs]
                except Exception:
                    runs = []
            
            # Keep up to last 15 runs
            runs.append(payload)
            if len(runs) > 15:
                runs = runs[-15:]

            with open(RUNS_FILE, "w", encoding="utf-8") as f:
                json.dump(runs, f, indent=2)
        except Exception as e:
            print(f"Warning: Failed to persist pipeline run: {e}")

scenario_manager = ScenarioManager()
