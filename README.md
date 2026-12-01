# 🤖 RoboSim — Budget-Based Robot Simulator Using Machine Learning

> **Final-Year Undergraduate Major Project (B.Tech Artificial Intelligence & Data Science)**  
> **Academic Year:** 2025–2026  
> **Institution:** K. J. Somaiya College of Engineering (Somaiya Vidyavihar University, Mumbai, India)  
> **Team Members:** Rehan Choudhary, Swaraj Jagtap  
> **Project Guide:** Mrs. Kiran Kumari  
> **Live Frontend Demo:** https://rehan-robot.vercel.app/

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Problem Statement & Objectives](#2-problem-statement--objectives)
3. [Key Features](#3-key-features)
4. [Complete System Architecture](#4-complete-system-architecture)
5. [Technology Stack](#5-technology-stack)
6. [Frontend Architecture](#6-frontend-architecture)
7. [Backend Architecture](#7-backend-architecture)
8. [Workflow Deep Dives](#8-workflow-deep-dives)
9. [Machine Learning Methodology & Benchmarks](#9-machine-learning-methodology--benchmarks)
10. [Dataset Inventory & Provenance](#10-dataset-inventory--provenance)
11. [Integrated Six-Scenario Evaluation Pipeline](#11-integrated-six-scenario-evaluation-pipeline)
12. [API Endpoint Reference](#12-api-endpoint-reference)
13. [Installation, Configuration & Startup](#13-installation-configuration--startup)
14. [Webots 3D Simulation Setup](#14-webots-3d-simulation-setup)
15. [Project Directory Structure](#15-project-directory-structure)
16. [Verification & Test Results](#16-verification--test-results)
17. [Screenshots](#17-screenshots)
18. [Known Limitations & Future Scope](#18-known-limitations--future-scope)
19. [Contributors & Acknowledgements](#19-contributors--acknowledgements)

---

## 1. Project Overview

**RoboSim** is an end-to-end, full-stack mobile robotics design, electrical validation, physics simulation, and machine learning evaluation platform. Rather than building physical prototypes through trial and error, engineers, students, and researchers can specify target budget constraints (in INR ₹), payload weight, mobility architecture, sensor suite, and operating environment.

RoboSim automatically synthesizes a compatible **Bill of Materials (BOM)** from **36 verified hardware components** across **10 categories**, performs electrical and physical safety checks, dynamically generates a **hardware architecture block diagram**, links every component to its **genuine manufacturer datasheet**, simulates dual-robot **differential-drive navigation** using $A^*$ pathfinding and Webots 3D kinematics, evaluates **14 Scikit-Learn ML algorithms** under strict anti-leakage `700 / 150 / 150` partitioning, and executes an automated **2 Environments × 3 Budget Configurations** experimental evaluation matrix.

---

## 2. Problem Statement & Objectives

### Problem Statement
Designing an autonomous mobile robot involves complex multi-objective trade-offs across component cost, battery capacity, motor torque, sensor fidelity, electrical voltage compatibility, and terrain difficulty. Existing robotic simulators (such as Gazebo or standalone Webots) focus purely on physics and control, offering no integrated **budget optimization**, **BOM hardware validation**, **datasheet verification**, or **rapid ML feasibility estimation**.

### Objectives
- Design a **budget-constrained component recommendation engine** across 10 robotics hardware categories (`microcontroller`, `processor`, `motors`, `motor_driver`, `battery`, `sensors`, `camera`, `communication`, `chassis`, `peripherals`).
- Enforce automated **electrical, physical, mechanical, and budget validation** before simulation.
- Provide **interactive hardware block diagrams** routing power rails, PWM signals, sensor buses, and telemetry links.
- Integrate **official manufacturer-published technical datasheets** for all 36 cataloged components.
- Support **dynamic environment selection**, natural-language **custom environment synthesis**, and valid **Start/Goal waypoint pathfinding ($A^*$)** on $30 \times 20$ occupancy grids.
- Deliver **dual-robot 3D Webots simulation** comparing Recommended vs. Baseline builds alongside exportable `.wbt` / `.proto` Webots project archives.
- Train and benchmark **14 ML algorithms** (8 Regressors + 6 Classifiers) using strict `700 / 150 / 150` Train/Val/Test isolation with `StandardScaler` fit strictly on training samples.
- Execute a reproducible **Integrated Six-Scenario Pipeline** (`Agriculture` & `Hospital` × `Low`, `Medium`, `High` budgets) combining physics telemetry, ML predictions, and multi-criteria scoring.

---

## 3. Key Features

1. **Dynamic Robot Requirements Specification:** Configure target budget (`₹3,000`–`₹1,00,000+`), mission purpose, mobility (`wheeled`, `tracked`, `omnidirectional`, `articulated_arm`), payload (kg), and perception sensors with live pre-BOM feasibility checks.
2. **Budget-Optimized BOM & Compatibility Engine:** Scores and selects components while preventing single-part budget overruns, enforcing voltage compatibility, and auto-injecting LM2596 buck converters when high-voltage LiPo packs drive 5V/3.3V logic.
3. **Component & Simulation Validation Engine:** Evaluates parameter bounds, essential subsystem coverage, battery-to-logic voltage safety, payload limits, coordinate/obstacle bounds, and simulation output energy realism.
4. **Dynamic Hardware Block Diagram Visualizer:** Generates subsystem-grouped schematics (`Power`, `Brain`, `Motors`, `Sensors`, `Communication`, `Chassis`, `Peripherals`) with color-coded directed edges for `Power Rails`, `PWM Control`, `Sensor Data`, and `Telemetry RF`, plus missing/incompatible link diagnostics.
5. **Genuine Manufacturer Datasheet Integration:** All **36/36 components** link directly to verified manufacturer PDFs or official product portals (Espressif, Arduino, Raspberry Pi, Slamtec, Intel RealSense, STMicroelectronics, Texas Instruments, STEPPERONLINE, GenX, Bosch Sensortec, etc.).
6. **Environment Catalog & Custom Prompt Generator:** 8 pre-built robotics environments plus rule-based/prompt-driven custom environment generation (`width`, `length`, `obstacles`, `friction`, `lighting`, `temperature`).
7. **Interactive $A^*$ Start/Goal Pathfinding:** Validates Start and Destination coordinates against $30 \times 20$ grid bounds and obstacle coordinates before computing 8-directional Euclidean $A^*$ paths.
8. **Webots 3D Physics Simulator & Dual-Robot Comparison:** Interactive Three.js WebGL simulation comparing **Robot 1 (AI Recommended)** vs. **Robot 2 (Baseline)** with independent start/goal waypoints, 5-ray distance sensors, live 10Hz rating tracker, camera views (`3D Orbit`, `Chase Cam`, `Top-Down`, `Robot POV`), and downloadable Webots `.zip` project export.
9. **LLM Component Explainer & RoboArchitect AI Chat:** Contextual hardware explanations via Groq API (`openai/gpt-oss-120b`) with deterministic template fallback when `GROQ_API_KEY` is omitted.
10. **Automated Best ML Model Selection Dashboard:** Benchmarks 8 Regressors & 6 Classifiers on 1,000 navigation runs, exposes confusion matrices and residual errors on 150 untouched test rows, and runs real-time inference.
11. **Integrated Six-Scenario Pipeline:** One-click evaluation across `agri_low`, `agri_medium`, `agri_high`, `hosp_low`, `hosp_medium`, `hosp_high` with per-scenario retry isolation, Budget ROI analytics, ML-vs-Physics validation, and transparent multi-criteria winners.

---

## 4. Complete System Architecture

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                        NEXT.JS 16 FRONTEND (Port 3000)                       │
│  CyberpunkHero · Requirements · BOM & Datasheets · ValidationPanel ·         │
│  RobotBlockDiagram · EnvironmentMap · Webots3DSimulator · LiveRatingPanel ·  │
│  BestMLModelDashboard · IntegratedPipelineView (6 Scenarios, 6 Analysis Tabs)│
└──────────────────────────────────────┬───────────────────────────────────────┘
                                       │ REST / JSON (src/lib/api.ts)
                                       ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                       FASTAPI BACKEND API (Port 8000)                        │
│                         backend/main.py & api/routes.py                      │
├──────────────────┬───────────────────┬───────────────────┬───────────────────┤
│ Core Design      │ Validation &      │ Physics & Webots  │ ML & Pipeline     │
│ - recommendation │ - validation      │ - simulation      │ - ml/evaluation   │
│   /engine.py     │   /validator.py   │   /engine.py      │   (14 algorithms) │
│ - environment    │ - analytics       │ - simulation      │ - ml/pipeline.py  │
│   /generator.py  │   /diagram.py     │   /pathfinder.py  │ - pipeline/       │
│ - datasheet      │ - llm/explainer   │ - webots          │   scenario_mgr    │
│   /service.py    │   (Groq + Fallback│   /manager.py     │   execution_eng   │
│ - database       │                   │                   │   scoring.py      │
│   /repository.py │                   │                   │   comparison_eng  │
└────────┬─────────┴─────────┬─────────┴─────────┬─────────┴─────────┬─────────┘
         │                   │                   │                   │
         ▼                   ▼                   ▼                   ▼
   data/components/    data/datasheets/    webots_project/     dataset/ &
   data/environments/  & OEM URLs          (.wbt/.proto/.py)   models/trained/
```

---

## 5. Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js `16.2.4` (Webpack build), React `18`, TypeScript `5`, Tailwind CSS `3.4.1`, Three.js `0.186.1`, Framer Motion `12.38`, Lucide React |
| **Backend API** | Python `3.10+` (verified on Python `3.14`), FastAPI `>=0.115`, Uvicorn, Pydantic `>=2.0`, `python-dotenv` |
| **Machine Learning** | Scikit-Learn (`Ridge`, `LinearRegression`, `GradientBoosting`, `RandomForest`, `ExtraTrees`, `HistGradientBoosting`, `DecisionTree`, `SVR`, `SVC`, `LogisticRegression`, `StandardScaler`), Pandas, NumPy, Joblib |
| **3D & Physics** | Three.js WebGL Viewport, Cyberbotics Webots (`R2023b+`, ODE Physics, `BudgetRobot.proto`, `.wbt` generator), $A^*$ Grid Pathfinder |
| **LLM Integration** | Groq Chat Completions API (`openai/gpt-oss-120b` default) + built-in deterministic fallback |
| **Testing** | Pytest (`66` automated unit & API integration tests), `httpx` / `TestClient`, Next.js `tsc --noEmit` & production `next build` |

---

## 6. Frontend Architecture

Implemented inside `src/`:
- `src/app/page.tsx`: Main multi-module dashboard (`#requirements`, `#bom`, `#environments`, `#simulation`, `#results`, `#pipeline`, `#about`).
- `src/app/api/chat/route.ts`: Next.js API route powering **RoboArchitect AI** (`GROQ_API_KEY` + catalog-constrained heuristic fallback).
- `src/components/CyberpunkHero.tsx` & `HeroCanvasAnimation.tsx`: Animated hero landing header and canvas timeline showcase.
- `src/components/ValidationPanel.tsx`: Visualizes PASS/WARNING/FAILED diagnostic checks for hardware stacks and simulation outputs.
- `src/components/RobotBlockDiagram.tsx`: Interactive subsystem schematic flow & signal bus filter (`Power Rails`, `PWM`, `Sensor Data`, `Telemetry RF`).
- `src/components/DatasheetModal.tsx`: Modal inspector for electrical parameters, current calculations, and OEM datasheet links.
- `src/components/EnvironmentMap.tsx`: Interactive $30 \times 20$ coordinate grid previewing environment obstacles and Start/Goal waypoints.
- `src/components/Webots3DSimulator.tsx` & `LiveRatingPanel.tsx`: Dual-robot WebGL simulation with real-time 10Hz score evolution, collision counter, and Webots `.zip` export.
- `src/components/BestMLModelDashboard.tsx`: Displays `700/150/150` dataset partition splits, 14-model comparison tables, confusion matrix, untouched test error samples, and live ML inference form.
- `src/components/IntegratedPipelineView.tsx`: Controls waypoint selection across Agriculture & Hospital and renders 6 scenario status cards + 6 tabs (`Leaderboard Table`, `Environment Comparison`, `Budget Scaling ROI`, `ML vs Physics`, `Scoring & Winners`, `Visual Charts`).
- `src/lib/api.ts`: Typed REST client communicating with FastAPI endpoints (`NEXT_PUBLIC_API_URL`, default `http://localhost:8000/api`).

---

## 7. Backend Architecture

Implemented inside `backend/`:
- `backend/main.py` & `backend/config/settings.py`: FastAPI entrypoint with CORS middleware and centralized path/weight configuration.
- `backend/models/schemas.py`: Strict Pydantic models for components, robot requirements, environments, simulations, LLM explanations, and comparisons.
- `backend/database/repository.py`: Loads and persists `data/components/components.json` and `data/environments/environments.json`.
- `backend/recommendation/engine.py`: Multi-attribute component scorer matching budget, terrain suitability, payload capacity, sensors, and mobility type.
- `backend/validation/validator.py`: Validates component parameters, essential subsystems, voltage rails, buck converter rules, payload bounds, coordinates, and simulation output conservation.
- `backend/analytics/diagram.py` & `comparison.py`: Generates directed hardware architecture graphs and Robot A vs. Robot B trade-off analyses.
- `backend/datasheet/service.py`: Resolves manufacturer datasheet metadata, estimated operating current (`P / V`), and local PDF fallbacks.
- `backend/environment/generator.py`: Generates custom environment configs from natural language prompts or structured sliders.
- `backend/simulation/pathfinder.py` & `engine.py`: Computes 8-directional Euclidean $A^*$ paths on $30 \times 20$ grids and simulates speed, obstacle avoidance, energy drain, and live ratings.
- `backend/webots/manager.py`: Detects local Webots installations, dynamically generates `.wbt` world files, and zips `webots_project/` for download.
- `backend/ml/evaluation.py` & `pipeline.py`: Runs the 14-model benchmark (`MLModelEvaluator`) and auxiliary synthetic simulation pipeline (`MLPipeline`).
- `backend/pipeline/`: Six-scenario orchestrator (`integrated_pipeline.py`, `scenario_manager.py`, `configuration_manager.py`, `execution_engine.py`, `metrics_collector.py`, `scoring.py`, `comparison_engine.py`).

---

## 8. Workflow Deep Dives

### Budget-Based Component Recommendation & BOM Generation
1. User specifies budget (INR), purpose, mobility type, payload (kg), and required sensors (`POST /api/recommend`).
2. `RecommendationEngine` iterates across 10 hardware categories, computing a utility score (`performance_rating * 20` + environment match `+25` + application match `+20` + sensor match `+35` + mobility match `+30..50` + payload match `+30` − budget share penalty `-40`).
3. If battery voltage exceeds 5V logic requirements (e.g., 11.1V LiPo with ESP32/Arduino), an `LM2596` DC-DC Buck Converter is validated/recommended alongside compatibility warnings.
4. Outputs complete BOM with total cost, remaining budget, total weight (kg), power draw (W), validation report, and block diagram.

### Component Compatibility & Validation
`SystemValidator` executes checks across:
- **Parameter Integrity:** Ensures positive price, weight, non-negative power consumption, and valid voltage strings.
- **Subsystem Completeness:** Verifies presence of Brain (`microcontroller`/`processor`), Motors, Motor Driver, Battery, Chassis, and Sensors.
- **Electrical Safety:** Flags missing step-down voltage regulation when battery voltage exceeds logic rail limits and verifies logic-level voltage alignment.
- **Budget & Payload Compliance:** Validates total BOM cost against budget and verifies motor/chassis capacity vs. requested payload.
- **Pre/Post-Simulation Bounds:** Rejects identical Start/Goal coordinates, out-of-bounds points (`[0..29, 0..19]`), or coordinates placed inside obstacles.

### Manufacturer Datasheet References
Every component in `data/components/components.json` (`36/36` verified) stores `manufacturer`, `part_number`, `datasheet_url`, `official_portal_url`, `datasheet_verified`, and `key_datasheet_parameters`. Clicking **Datasheet** under any BOM component opens the official manufacturer PDF or product documentation page in a new browser tab.

### Environment Selection, Custom Creation & Start/Goal Coordinates
Users select from 8 built-in environments (such as `agricultural_field`, `hospital`, `warehouse`, `indoor_room`, `outdoor_terrain`, `obstacle_course`, `smart_home`, `industrial_environment`) or generate custom environments (`POST /api/environment/custom`). For pathfinding (`GET /api/environments/{env_id}/waypoints`), Start and Goal coordinates are chosen from validated grid waypoints avoiding terrain obstacles before $A^*$ computes the trajectory.

---

## 9. Machine Learning Methodology & Benchmarks

Implemented in `backend/ml/evaluation.py` (`MLModelEvaluator`):

### Data Splitting & Anti-Leakage Architecture
- **Dataset:** `dataset/pathfinding_robot_navigation_dataset.csv` (**1,000 rows**)
- **Strict Integer Partitioning:**
  - **Training Set:** `700` samples (`70%`)
  - **Validation Set:** `150` samples (`15%`, used strictly for algorithm selection)
  - **Untouched Test Holdout:** `150` samples (`15%`, evaluated once for final generalization metrics)
- **Leakage Prevention:** `StandardScaler` is fitted **exclusively** on the 700 training rows (`scaler.fit_transform(X_train)`), then applied without refitting to validation and test splits (`scaler.transform(...)`).

### 13 Input Features
`Start Position (X)`, `Start Position (Y)`, `Destination Position (X)`, `Destination Position (Y)`, `Static Object Count`, `Dynamic Object Count`, `Path Length (m)`, `Computation Time (ms)`, `Robot Weight (kg)`, `Battery Capacity (Wh)`, `Motor Power (W)`, `Payload Capacity (kg)`, `Max Speed (m/s)`.

### 14 Benchmarked Algorithms
- **8 Continuous Regressors (Target: `Energy Efficiency (%)`, Selection Criterion: Highest Validation $R^2$):**
  `Linear Regression`, `Ridge Regression` (`alpha=1.0`), `Decision Tree Regressor`, `Random Forest Regressor`, `Gradient Boosting Regressor`, `Extra Trees Regressor`, `Support Vector Regressor (SVR)`, `HistGradientBoosting Regressor`.
- **6 Binary Classifiers (Target: `Pathfinding Success`, Selection Criterion: Highest Validation $F_1$-Score):**
  `Logistic Regression`, `Decision Tree Classifier`, `Random Forest Classifier`, `Gradient Boosting Classifier`, `Support Vector Classifier (SVC)`, `Extra Trees Classifier`.

### Reproduced Untouched Test Set Results (150 Samples)
| Task | Winning Model | Key Selection Metric | Untouched Test Performance |
|---|---|---|---|
| **Continuous Energy Efficiency (%)** | **Ridge Regression** | Val $R^2 = 0.0175$ | **Test MAE:** `10.55%` \| **Test RMSE:** `13.85%` \| **Live 6-Scenario MAE:** `4.68%` |
| **Binary Mission Success (1/0)** | **Gradient Boosting Classifier** | Val $F_1 = 0.9321$ | **Test Accuracy:** `86.67%` \| **Precision:** `90.65%` \| **Recall:** `90.65%` \| **$F_1$:** `0.9065` |

*Confusion Matrix (150 Test Missions — Gradient Boosting Classifier):* `TN = 33`, `FP = 10`, `FN = 10`, `TP = 97` (`130 / 150` correct).

**Saved Model Artifacts:**
- `backend/ml/saved_models/best_energy_regressor.pkl`
- `backend/ml/saved_models/best_success_classifier.pkl`
- `src/ml/robot_energy_regressor.pkl` & `src/ml/robot_success_classifier.pkl`
- `models/trained/robot_ml_pipeline.pkl` (generated by `backend/ml/pipeline.py`)

---

## 10. Dataset Inventory & Provenance

All datasets required to run the backend, frontend recommendations, ML training/evaluation, and 6-scenario pipeline are included directly in this repository (all files are `< 5 MB`; Git LFS is not required).

| File Path | Records & Shape | Provenance / Source Type | Purpose & Targets |
|---|---|---|---|
| `dataset/pathfinding_robot_navigation_dataset.csv` | `1,000` rows × `30` cols (`384 KB`) | **Simulation-generated synthetic benchmark dataset** (1,000 randomized kinematic navigation runs augmented with robot hardware specs & physics-derived energy formula `100 - Battery Consumed %`) | Primary dataset for Feature 5 (`MLModelEvaluator`) & Feature 6 (`execution_engine.py`). **Targets:** `Pathfinding Success` (0/1), `Energy Efficiency (%)`. |
| `data/training/synthetic_simulation_dataset.csv` | `1,500` rows × `17` cols (`121 KB`) | **Programmatically generated synthetic physics dataset** created deterministically by `backend/ml/pipeline.py` (`np.random.seed(42)`) | Auxiliary training data for `MLPipeline`. **Targets:** `predicted_task_success`, `predicted_battery_consumption`, `predicted_performance_score`. |
| `data/components/components.json` | `36` components (`56 KB`) | **Curated real-world hardware catalog** with INR market prices, specs, and verified OEM datasheet URLs across 10 categories | Powers BOM recommendation, validation, block diagram generation, and datasheet views. |
| `data/environments/environments.json` | `12` entries (`8` standard + `4` custom, `14 KB`) | **Curated environment definitions** with dimensions, friction coefficients, obstacle counts, and $30 \times 20$ waypoints | Powers environment selection, $A^*$ waypoint pathfinding, and 6-scenario evaluations. |
| `dataset/robot_components_dataset.csv` & `.xlsx` | `15` rows × `4` cols (`< 11 KB`) | **Initial reference component table** (early tabular prototype) | Reference tabular inventory alongside `components.json`. |

### Physical Energy Formula Grounding
Targets in `pathfinding_robot_navigation_dataset.csv` and live pipeline evaluations follow:
$$P_{\text{total}} = P_{\text{avionics}} + 0.25 \cdot P_{\text{motor}} + (M_{\text{robot}} \cdot g \cdot \mu \cdot v)$$
$$\text{Operating Hours} = \frac{\text{Battery Capacity (Wh)} \cdot 0.80}{P_{\text{total}}}, \quad \text{Battery Consumed \%} = \frac{\text{Mission Duration (min)}}{\text{Operating Duration (min)}} \times 100\%$$
$$\text{Energy Efficiency (\%)} = 100.0 - \text{Battery Consumed \%}$$

*Transparency Note:* No synthetic or simulated dataset in this repository is claimed to be field telemetry recorded from physical outdoor hardware trials.

---

## 11. Integrated Six-Scenario Evaluation Pipeline

Executed via `POST /api/pipeline/run`, comparing **3 Budget Configurations** (`Low` ₹4,750, `Medium` ₹14,900, `High` ₹60,650) across **2 contrasting environments**:

| Scenario ID | Environment | Budget Tier | Total Cost | Energy Consumed | Physics Energy Eff. | ML Pred. Eff. | Task Completion | Composite Score | Status |
|---|---|---|---:|---:|---:|---:|---:|---:|:---:|
| **`agri_low`** | Agricultural Crop Field | Low-Budget | ₹4,750 | 2.35 Wh | 87.3% | 80.62% | 57.6% | **74.4 / 100** | **Agri & Overall Winner** |
| **`agri_medium`** | Agricultural Crop Field | Medium-Budget | ₹14,900 | 7.83 Wh | 76.5% | 80.69% | 79.7% | 69.5 / 100 | Completed |
| **`agri_high`** | Agricultural Crop Field | High-Budget | ₹60,650 | 17.24 Wh | 76.7% | 80.88% | 86.5% | 54.3 / 100 | Completed |
| **`hosp_low`** | Medical Hospital Corridor | Low-Budget | ₹4,750 | 2.35 Wh | 87.3% | 78.59% | 63.6% | 65.8 / 100 | Completed |
| **`hosp_medium`** | Medical Hospital Corridor | Medium-Budget | ₹14,900 | 7.83 Wh | 76.5% | 78.66% | 85.7% | 65.5 / 100 | Completed |
| **`hosp_high`** | Medical Hospital Corridor | High-Budget | ₹60,650 | 17.24 Wh | 76.7% | 78.85% | 92.5% | **66.6 / 100** | **Hospital Winner** |

- **Transparent Multi-Criteria Weights (`backend/pipeline/scoring.py`):** Navigation Efficiency (`25%`), Energy Efficiency (`25%`), Mission Success (`25%`), Obstacle Avoidance (`15%`), Cost Efficiency (`10%`).
- **Budget Scaling ROI:** Cost per score point scales as **₹67.76/pt** (`Low`), **₹220.74/pt** (`Medium`), and **₹1,004.14/pt** (`High`). High-Budget delivers superior task completion (**89.5% avg**) and speed (`1533.5s` vs `7788.7s`), making it optimal for safety-critical Hospital transport, whereas Low-Budget maximizes Pareto cost-energy efficiency in Agriculture.

---

## 12. API Endpoint Reference

FastAPI serves all REST endpoints under `/api` (interactive OpenAPI docs at `http://localhost:8000/docs`):

| Category | Method | Endpoint | Description |
|---|---|---|---|
| **Health** | `GET` | `/api/health` | Service status check |
| **Catalog & Env** | `GET` / `POST` | `/api/components`, `/api/components/{comp_id}` | List, filter by category, retrieve, or add components |
| **Environments** | `GET` / `POST` | `/api/environments`, `/api/environments/{env_id}`, `/api/environment/custom` | List environments, inspect metadata, or generate custom environment |
| **Waypoints** | `GET` | `/api/environments/{env_id}/waypoints` | Retrieve $30 \times 20$ obstacles and valid navigation waypoints |
| **Design & BOM** | `POST` | `/api/recommend`, `/api/explain-component`, `/api/compare` | Budget BOM recommendation, LLM explanation, Robot A vs B comparison |
| **Validation & Diagram** | `POST` | `/api/validate/components`, `/api/validate/simulation-input`, `/api/validate/simulation`, `/api/analytics/diagram` | Electrical/budget/physics validation and block diagram graph generation |
| **Datasheets** | `GET` / `POST` | `/api/datasheets`, `/api/datasheets/{comp_id}`, `/api/datasheets/configuration`, `/api/datasheet/{comp_id}/view`, `/api/datasheet/audit` | Official OEM datasheet records, configuration batches, and coverage audit |
| **Simulation & Webots** | `GET` / `POST` | `/api/simulate`, `/api/simulation/rate-telemetry`, `/api/webots/status`, `/api/webots/generate-world`, `/api/webots/download-project` | $A^*$ pathfinding simulation, live rating, Webots `.wbt` generation & zip export |
| **ML Pipeline** | `GET` / `POST` | `/api/ml/evaluation`, `/api/ml/retrain`, `/api/ml/predict` | Benchmark 14 models, force scratch retrain, run live predictions |
| **6-Scenario Matrix** | `GET` / `POST` | `/api/pipeline/presets`, `/api/pipeline/run`, `/api/pipeline/run/{scenario_id}`, `/api/pipeline/retry/{scenario_id}`, `/api/pipeline/status`, `/api/pipeline/results`, `/api/pipeline/comparison`, `/api/pipeline/summary` | Execute and inspect the 2 Environments × 3 Budgets experimental matrix |
| **Next.js API** | `POST` | `/api/chat` | RoboArchitect AI catalog-constrained chat endpoint (Frontend server) |

---

## 13. Installation, Configuration & Startup

### Prerequisites
- **Python:** `3.10+` (Verified on Python `3.14.7`)
- **Node.js & npm:** Node.js `v18+` (for Next.js `16.2.4`)
- **Webots (Optional):** Cyberbotics Webots `R2023b+` for native desktop 3D execution (built-in WebGL 3D simulator runs in browser without desktop Webots)

### 1. Clone & Configure Environment
```bash
git clone https://github.com/rehanchoudhary-coder/robots.git
cd robots
cp .env.example .env
```
Edit `.env` if needed (`GROQ_API_KEY` is optional; if left as placeholder or empty, built-in engineering fallback templates operate automatically).

### 2. Backend Setup & Startup
```bash
# Create and activate a virtual environment (recommended)
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
Verify backend health at `http://127.0.0.1:8000/api/health` and Swagger docs at `http://127.0.0.1:8000/docs`.

### 3. Frontend Setup & Startup
In a second terminal from the repository root:
```bash
npm install
npm run dev
```
Open **`http://localhost:3000`** in your browser. For a production build, run `npm run build && npm run start`. On Windows, you can also inspect/launch both services via `start_app.bat`.

### 4. Standalone ML Training & Evaluation
```bash
# Re-train and benchmark all 14 algorithms in backend/ml/evaluation.py (700/150/150 split)
python -c "from backend.ml.evaluation import ml_evaluator; res = ml_evaluator.evaluate_models(force_retrain=True); print(res['classification']['best_model'], res['regression']['best_model'])"

# Or run the standalone CLI benchmark script
python train_ml_model.py
```

### 5. Running Tests
```bash
python -m pytest tests/ -v
```

---

## 14. Webots 3D Simulation Setup

RoboSim runs an interactive **Three.js WebGL 3D differential-drive simulation** directly in the browser, and also packages a native **Cyberbotics Webots** project under `webots_project/`:
- `webots_project/worlds/budget_robot_arena.wbt`: R2023b VRML world with differential-drive arena, lighting, and obstacles (`basicTimeStep 16`, gravity `[0, 0, -9.81]`).
- `webots_project/protos/BudgetRobot.proto`: Parametric differential-drive robot PROTO node.
- `webots_project/controllers/smart_robot_controller/smart_robot_controller.py`: Controller implementing wheel PID kinematics, 5× distance sensors, Braitenberg obstacle avoidance, LiDAR, GPS, and Compass odometry.
- `webots_project/controllers/simulation_supervisor/simulation_supervisor.py`: Supervisor controller for arena telemetry.

To run natively in Webots desktop:
1. Download Webots (`R2023b` or later) from https://cyberbotics.com/#download (optionally set `WEBOTS_HOME` in `.env`).
2. Either click **Export Webots .WBT** in the UI (`GET /api/webots/download-project`) or open `webots_project/worlds/budget_robot_arena.wbt` directly inside Webots and press **Play**.

---

## 15. Project Directory Structure

```
robots/
├── backend/                          # Python FastAPI Backend
│   ├── main.py                       # FastAPI entrypoint & CORS config
│   ├── api/routes.py                 # All REST endpoints (/api/*)
│   ├── config/settings.py            # Paths, env vars & default scoring weights
│   ├── models/schemas.py             # Pydantic request/response models
│   ├── database/repository.py        # Component & environment JSON repository
│   ├── recommendation/engine.py      # Budget-based BOM engine
│   ├── validation/validator.py       # Electrical, physical & bounds validator
│   ├── analytics/                    # Block diagram generator & robot comparison
│   ├── datasheet/service.py          # OEM datasheet metadata & audit service
│   ├── environment/generator.py      # Custom prompt/parametric env generator
│   ├── llm/explainer.py              # Groq LLM & deterministic template explainer
│   ├── ml/                           # 14-model benchmark (evaluation.py), pipeline.py & .pkl models
│   ├── pipeline/                     # Feature 6: 2x3 integrated evaluation matrix & scoring
│   ├── simulation/                   # A* pathfinder & physics telemetry engine
│   └── webots/manager.py             # Webots detection, .wbt generator & zip exporter
├── src/                              # Next.js 16 + TypeScript Frontend
│   ├── app/                          # App Router pages, layout, CSS & /api/chat route
│   ├── components/                   # Interactive UI modules (Simulator, Pipeline, ML Dashboard, BOM, Block Diagram)
│   ├── data/robotics.ts              # Frontend catalog fallback types/data
│   ├── lib/                          # API client (api.ts) & browser kinematic/ML helpers
│   └── ml/                           # Synced winning regressor & classifier .pkl artifacts
├── data/                             # Structured catalogs, training CSV & local PDFs
│   ├── components/components.json    # 36 verified hardware components
│   ├── environments/environments.json# 12 environment definitions & waypoints
│   ├── datasheets/                   # Local fallback datasheet PDFs
│   └── training/synthetic_simulation_dataset.csv # 1,500 synthetic physics training rows
├── dataset/                          # Primary ML datasets
│   ├── pathfinding_robot_navigation_dataset.csv  # 1,000-row 30-col benchmark dataset
│   ├── robot_components_dataset.csv  # Component tabular reference
│   └── robot_components_dataset.csv.xlsx
├── models/trained/                   # Serialized MLPipeline artifact (robot_ml_pipeline.pkl)
├── webots_project/                   # Native Webots R2023b world, PROTO & Python controllers
├── tests/                            # 13 pytest test modules (66 automated tests)
├── docs/screenshots/                 # Verified UI screenshots across all project workflows
├── public/                           # Static assets, 192 hero frames, icons & manifest
├── report/                           # Project report generation scripts & figures
├── train_ml_model.py                 # Standalone multi-model CLI benchmark script
├── requirements.txt                  # Python backend dependencies
├── package.json & package-lock.json  # Frontend dependencies & scripts
├── .env.example                      # Safe environment variable template
└── README.md                         # Complete project documentation
```

---

## 16. Verification & Test Results

Verified directly prior to publication:
- **Backend Automated Test Suite (`python -m pytest tests/ -v`):** **66 passed, 0 failed** across all 13 test modules (`test_api`, `test_automatic_best_ml_model`, `test_block_diagram`, `test_budget`, `test_datasheets`, `test_environment`, `test_environment_selection`, `test_feature6_integrated_pipeline`, `test_monthly_review_features`, `test_recommendation`, `test_simulation`, `test_validation_engine`, `test_webots`).
- **TypeScript Type Check (`npx tsc --noEmit`):** **0 errors**.
- **Production Frontend Build (`npm run build`):** Compiled successfully (`next build --webpack`), static & dynamic routes generated cleanly.
- **ML Reproducibility Check:** Confirmed `700 / 150 / 150` splits, untouched test metrics reproduced, and live 6-scenario predictions aligned with physics calculations (`4.68%` MAE, `83.3%` live scenario success accuracy).

---

## 17. Screenshots

| Requirements & Pre-BOM Feasibility | BOM Generation & Validation Engine |
|:---:|:---:|
| ![Robot Requirements](docs/screenshots/02_robot_requirements.png) | ![BOM and Validation](docs/screenshots/03_bom_and_validation.png) |

| Dynamic Hardware Block Diagram | Environment Selection |
|:---:|:---:|
| ![Robot Block Diagram](docs/screenshots/04_robot_block_diagram.png) | ![Environment Selection](docs/screenshots/05_environment_selection.png) |

| Webots 3D Physics & Live Telemetry | Automated Best ML Model Dashboard |
|:---:|:---:|
| ![Webots 3D Simulation](docs/screenshots/06_webots_3d_simulation.png) | ![ML Analysis Dashboard](docs/screenshots/07_ml_analysis_dashboard.png) |

| Integrated 6-Scenario Leaderboard | Budget Scaling ROI Analysis |
|:---:|:---:|
| ![Pipeline Leaderboard](docs/screenshots/08_pipeline_leaderboard.png) | ![Budget Scaling ROI](docs/screenshots/10_pipeline_budget_roi.png) |

| ML vs. Physics Validation | Strategic Winners & MCDA Scoring |
|:---:|:---:|
| ![ML vs Physics](docs/screenshots/11_pipeline_ml_vs_physics.png) | ![Scoring and Winners](docs/screenshots/12_pipeline_scoring_winners.png) |

---

## 18. Known Limitations & Future Scope

### Known Limitations
1. **Simulated Benchmark Dataset:** ML models are trained on simulation-generated navigation data (`1,000` runs) rather than field telemetry collected from physical hardware prototypes.
2. **Linear Fit vs. Non-Linear Physics:** Continuous energy efficiency regression exhibits low linear $R^2$ (`0.0175` Validation / `-0.0159` Test on Ridge Regression) due to non-linear rolling resistance interactions, though Ridge maintains a reliable `10.55%` Test MAE (`4.68%` live scenario MAE).
3. **Idealized Sensor & Soil Modeling:** Ground interactions use Coulomb friction coefficients rather than full deformable soil terramechanics, and sensors model idealized raycasting/Gaussian noise rather than specular glass glare or dust scattering.

### Future Scope
- Hardware-in-the-loop (HIL) validation logging real current/odometry telemetry from physical ESP32/Raspberry Pi rovers to fine-tune ML models.
- Live component pricing and stock synchronization via distributor APIs.
- Extension to aerial UAVs (drones) and multi-DOF manipulator workcells.

---

## 19. Contributors & Acknowledgements

- **Authors:** Rehan Choudhary, Swaraj Jagtap
- **Project Guide:** Mrs. Kiran Kumari
- **Department:** Artificial Intelligence and Data Science
- **Institute:** K. J. Somaiya College of Engineering, Somaiya Vidyavihar University, Mumbai (Academic Year 2025–2026)
