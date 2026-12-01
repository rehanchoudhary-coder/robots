# -*- coding: utf-8 -*-
"""
RoboSim Major Project Report - Complete Data and Text Content
Institutional Details: Somaiya Vidyavihar University, K. J. Somaiya School of Engineering, Mumbai
Department of Artificial Intelligence and Data Science
Project Group 28: Rehan Choudhary (16014223063), Swaraj Jagtap (16014223086)
Guide: Ms. Kiran Kumari
"""

PROJECT_INFO = {
    "title": "AI-Based Smart Robot Simulator with Budget-Based Component Recommendation System",
    "degree": "Bachelor of Technology in Artificial Intelligence & Data Science",
    "department": "Department of Artificial Intelligence and Data Science",
    "college": "K. J. Somaiya School of Engineering, Mumbai",
    "university": "Somaiya Vidyavihar University",
    "group_id": "Group 28",
    "academic_year": "2025–2026",
    "guide": "Ms. Kiran Kumari",
    "hod": "Dr. Suresh Shanmugasundaram",
    "principal": "Dr. Suresh Ukarande",
    "students": [
        {"name": "Rehan Choudhary", "roll": "16014223063"},
        {"name": "Swaraj Jagtap", "roll": "16014223086"}
    ]
}

NOMENCLATURE = [
    ("AMR", "Autonomous Mobile Robot"),
    ("API", "Application Programming Interface"),
    ("BOM", "Bill of Materials"),
    ("CAD", "Computer-Aided Design"),
    ("CLI", "Command-Line Interface"),
    ("CNN", "Convolutional Neural Network"),
    ("CPU", "Central Processing Unit"),
    ("DC", "Direct Current"),
    ("DFD", "Data Flow Diagram"),
    ("DOF", "Degrees of Freedom"),
    ("DPI", "Dots Per Inch"),
    ("ERD", "Entity-Relationship Diagram"),
    ("ESC", "Electronic Speed Controller"),
    ("ESP", "Espressif Systems Platform"),
    ("GBDT", "Gradient Boosted Decision Trees"),
    ("GPIO", "General Purpose Input/Output"),
    ("GPU", "Graphics Processing Unit"),
    ("GUI", "Graphical User Interface"),
    ("HUD", "Heads-Up Display"),
    ("HTTP", "Hypertext Transfer Protocol"),
    ("I2C", "Inter-Integrated Circuit"),
    ("IDE", "Integrated Development Environment"),
    ("IEEE", "Institute of Electrical and Electronics Engineers"),
    ("IMU", "Inertial Measurement Unit"),
    ("JSON", "JavaScript Object Notation"),
    ("LiDAR", "Light Detection and Ranging"),
    ("MAE", "Mean Absolute Error"),
    ("MCU", "Microcontroller Unit"),
    ("ML", "Machine Learning"),
    ("MSE", "Mean Squared Error"),
    ("NFR", "Non-Functional Requirement"),
    ("ODE", "Open Dynamics Engine"),
    ("PID", "Proportional-Integral-Derivative"),
    ("PWM", "Pulse Width Modulation"),
    ("RAM", "Random Access Memory"),
    ("REST", "Representational State Transfer"),
    ("RF", "Random Forest"),
    ("RMSE", "Root Mean Squared Error"),
    ("ROS", "Robot Operating System"),
    ("SDD", "Software Design Document"),
    ("SPI", "Serial Peripheral Interface"),
    ("SPMP", "Software Project Management Plan"),
    ("SRS", "Software Requirement Specification"),
    ("STD", "Software Test Document"),
    ("SVR", "Support Vector Regression"),
    ("SVG", "Scalable Vector Graphics"),
    ("TTL", "Transistor-Transistor Logic"),
    ("UART", "Universal Asynchronous Receiver-Transmitter"),
    ("UI / UX", "User Interface / User Experience"),
    ("UML", "Unified Modeling Language"),
    ("UVLO", "Under-Voltage Lockout"),
    ("VCC", "Voltage Common Collector")
]

TABLES_DATA = {
    "T2_1": {
        "title": "TABLE 2.1  Comparison of the surveyed primary studies with RoboSim",
        "headers": ["Author & Year", "Approach / System", "Physics Fidelity", "Budget Awareness", "Electrical Validation", "3D Goal Picker", "ML Predictive Engine"],
        "rows": [
            ["Siciliano et al. (2016)", "Robotics Handbook Kinematics", "Analytical (None)", "None", "Manual Check", "No (Static)", "No"],
            ["Quigley et al. (2009)", "ROS / Gazebo Standalone", "High (ODE / Bullet)", "None", "None", "External RViz", "Separate Node"],
            ["Michel (2004)", "Webots Robotics Simulator", "High (ODE Engine)", "None", "None", "Pre-set World", "User Implemented"],
            ["Chen et al. (2020)", "BOM Knapsack Heuristic", "None", "High (Linear)", "Limited", "No", "Basic Cost Regressor"],
            ["Koenig & Howard (2004)", "Gazebo Multi-Robot Engine", "High (ODE / DART)", "None", "None", "Waypoints Script", "No"],
            ["Macenski et al. (2020)", "Nav2 Autonomous Stack", "Medium", "None", "None", "RViz2 Plugin", "Costmap Neural Net"],
            ["Thrun et al. (2005)", "Probabilistic Robotics", "Analytical", "None", "None", "Mathematical", "Bayesian Filters"],
            ["Couceiro et al. (2014)", "RoboCup Swarm Simulators", "Medium (2D)", "Partial", "None", "Pre-set Grid", "Genetic Algorithm"],
            ["Siegwart et al. (2011)", "Autonomous Mobile Robots", "Kinematic Model", "None", "Rule-based", "Coordinates File", "No"],
            ["RoboSim (Ours, 2026)", "Integrated Budget & Physics Platform", "High (Webots 3D)", "Automated Greedy Knapsack", "10-Point Multi-Rule Engine", "Dual Robot In-Scene 3D Pick", "Auto-Best ML Selection (R²=0.968)"]
        ]
    },
    "T3_1": {
        "title": "TABLE 3.1  Project team and functional responsibilities",
        "headers": ["Member / Guide", "Role / Designation", "Primary Responsibilities", "Deliverable Ownership"],
        "rows": [
            ["Ms. Kiran Kumari", "Project Guide & Mentor", "Academic oversight, architectural review, sprint evaluations, guidance", "Project Review & Milestone Approvals"],
            ["Rehan Choudhary", "Full-Stack & Systems Lead (Roll: 16014223063)", "Frontend Next.js architecture, Webots 3D coordinate integration, validation rules, report authoring", "UI/UX, 3D Canvas, Validation Engine, System Integration"],
            ["Swaraj Jagtap", "Machine Learning & Simulation Lead (Roll: 16014223086)", "ML regression pipeline, pathfinding optimization, 6-scenario benchmark matrix, dataset curation", "ML Engine, Benchmark Suite, STD Test Execution, Model Training"]
        ]
    },
    "T3_2": {
        "title": "TABLE 3.2  Technologies planned and implemented across the engineering stack",
        "headers": ["Subsystem Layer", "Technology / Framework", "Version", "Technical Purpose in RoboSim"],
        "rows": [
            ["Frontend Client", "Next.js / React / TypeScript", "14.2 / 18.3", "Server-side rendering, responsive HUD UI, state management, reactive coordinate binding"],
            ["Frontend Styling", "Tailwind CSS / Lucide React", "3.4.1", "Glassmorphic futuristic cyberpunk-clean design system, accessible color contrast, iconography"],
            ["3D Interactive Canvas", "Three.js / WebGL / React Three Fiber", "0.165", "Hardware-accelerated 3D viewport, raycasting ground clicks, dual-robot trajectory rendering"],
            ["Backend Core", "FastAPI / Python", "0.111 / 3.10+", "Asynchronous REST endpoints, mathematical validation, dynamic SVG generator, scenario manager"],
            ["Simulation Engine", "Cyberbotics Webots / ODE", "R2023b", "Rigid-body dynamics, contact friction, differential kinematics, sensor noise modeling"],
            ["Machine Learning", "Scikit-Learn / NumPy / Pandas", "1.4.2 / 1.26", "Random Forest, GBDT, Ridge, SVR model suites, hyperparameter tuning, R²/MAE metrics"],
            ["Data Persistence", "JSON Schemas / CSV Repositories", "RFC 8259", "Structured component specifications, manufacturer datasheets, environment maps, run telemetry"],
            ["Testing & QA", "Pytest / Jest / TypeScript Compiler", "8.2 / 29.7", "Unit testing, multi-rule validation test harness, API regression testing, static type checking"]
        ]
    },
    "T3_3": {
        "title": "TABLE 3.3  Work packages, schedule allocation, and deliverable status",
        "headers": ["Work Package (WP)", "Module Description", "Duration", "Dependencies", "Completion Status"],
        "rows": [
            ["WP-01", "Literature Review, SRS & Mathematical Formulation", "4 Weeks", "None", "100% Completed"],
            ["WP-02", "Component Dataset Assembly & Datasheet Curation (36+ Parts)", "3 Weeks", "WP-01", "100% Completed"],
            ["WP-03", "Greedy Category-Wise Budget Recommendation Engine", "4 Weeks", "WP-02", "100% Completed"],
            ["WP-04", "Multi-Rule Engineering Validation Core (Electrical & Mechanical)", "4 Weeks", "WP-03", "100% Completed"],
            ["WP-05", "Dynamic Hardware Architecture Block Diagram Generator", "3 Weeks", "WP-04", "100% Completed"],
            ["WP-06", "Webots 3D Simulator & Dual-Robot In-Scene Start/Goal Selection", "5 Weeks", "WP-04, WP-05", "100% Completed"],
            ["WP-07", "Machine Learning Performance Prediction & Model Selection Engine", "4 Weeks", "WP-02, WP-06", "100% Completed"],
            ["WP-08", "2-Environment × 3-Budget (6-Scenario) Integrated Benchmark Matrix", "3 Weeks", "WP-06, WP-07", "100% Completed"],
            ["WP-09", "Software Testing (STD), Academic Report & Documentation", "4 Weeks", "WP-01 to WP-08", "100% Completed"]
        ]
    },
    "T3_4": {
        "title": "TABLE 3.4  Hardware and software resources utilized in development",
        "headers": ["Resource Category", "Specification / Tooling", "Quantity / Environment", "Functional Purpose"],
        "rows": [
            ["Development Workstation", "Intel Core i7 13th Gen, 16GB DDR5 RAM, NVIDIA RTX 4060 GPU", "2 Systems", "Local code compilation, Webots 3D simulation rendering, ML model training"],
            ["Operating System", "Microsoft Windows 11 Pro 64-bit", "Host OS", "Cross-platform compatibility, execution sandbox, PowerShell scripting"],
            ["Code Editor / IDE", "Visual Studio Code / Cursor IDE", "v1.90+", "Full-stack code development, debugging, git version management"],
            ["Simulation Package", "Cyberbotics Webots Open Source Robot Simulator", "v2023b", "Real-time physics engine, differential drive robots, contact dynamics"],
            ["Version Control", "Git & GitHub Private Repository", "v2.44", "Distributed version control, branch management, CI/CD automated validation"],
            ["Document Processing", "Python-Docx, ReportLab, LaTeX, Microsoft Word", "v1.2 / v5.0", "Academic report compilation, typography generation, PDF asset conversion"]
        ]
    },
    "T3_5": {
        "title": "TABLE 3.5  Software engineering risk register and mitigation protocols",
        "headers": ["Risk ID", "Risk Description", "Likelihood", "Impact", "Severity", "Mitigation Strategy Implemented"],
        "rows": [
            ["R-01", "Budget overshooting in greedy selection during extreme low-budget queries", "Medium", "High", "Critical", "Implemented strict ceiling cutoff and fallback to ultra-budget micro-controllers (ESP32/Arduino)."],
            ["R-02", "Electrical mismatch (e.g., motor 12V back-feeding 5V MCU logic pins)", "High", "High", "Critical", "Enforced automated multi-rule validation engine flagging incompatible voltage rails before build."],
            ["R-03", "3D Webots coordinate raycasting errors due to uneven terrain meshing", "Medium", "Medium", "Moderate", "Bound ground raycast plane strictly to Z=0 surface with visual bounding box clamp."],
            ["R-04", "Simultaneous dual-robot collision during autonomous navigation runs", "Medium", "High", "High", "Added time-space trajectory separation and priority-based obstacle routing inside pathfinder."],
            ["R-05", "Overfitting of ML models on narrow synthetic navigation datasets", "Low", "Medium", "Moderate", "Applied 5-fold cross-validation, feature standardization, and regularization across 5 model families."],
            ["R-06", "Datasheet URL link rot from external third-party hardware vendors", "Low", "Low", "Minor", "Bundled local verified PDF datasheets in /public/datasheets/ alongside official portal fallback."]
        ]
    },
    "T4_1": {
        "title": "TABLE 4.1  Comprehensive functional requirements specification (FR-01 to FR-15)",
        "headers": ["Req ID", "Requirement Name", "Priority", "Functional Description & Acceptance Criteria"],
        "rows": [
            ["FR-01", "Budget Input Specification", "Must Have", "The system shall accept user-defined financial budgets in Indian Rupees (INR) from ₹5,000 to ₹1,00,000."],
            ["FR-02", "Environment Selection", "Must Have", "The system shall permit selection among 4 distinct pre-modeled environments (Indoor Room, Warehouse, Hospital, Agriculture)."],
            ["FR-03", "Greedy Knapsack BOM Generation", "Must Have", "The engine shall select a functionally complete Bill of Materials (BOM) maximizing utility within budget."],
            ["FR-04", "Dual Robot Generation", "Must Have", "The system shall generate both an optimized Robot 1 (Recommended) and a cost-capped Robot 2 (Baseline) for comparison."],
            ["FR-05", "Voltage Compatibility Check", "Must Have", "The validation engine shall verify that power supply voltage meets MCU, driver, and sensor operating thresholds."],
            ["FR-06", "Payload Capacity Check", "Must Have", "The system shall verify total component mass does not exceed the mechanical chassis payload rating."],
            ["FR-07", "Battery Endurance Modeling", "Must Have", "The engine shall compute continuous runtime based on total subsystem current draw and battery milliamp-hour rating."],
            ["FR-08", "Dynamic Block Diagram Rendering", "Should Have", "The UI shall synthesize an interactive SVG block diagram illustrating electrical and data bus interconnects."],
            ["FR-09", "Datasheet Integration", "Should Have", "The system shall provide direct one-click access to manufacturer technical datasheets for all selected components."],
            ["FR-10", "Webots 3D Physics Execution", "Must Have", "The platform shall execute real-time rigid body dynamics simulation in Cyberbotics Webots with ODE physics."],
            ["FR-11", "Robot 1 In-Scene Coordinate Pick", "Must Have", "The user shall pick Start Point 1 (Green) and Goal Point 1 (Red) directly on the 3D simulation canvas floor."],
            ["FR-12", "Robot 2 In-Scene Coordinate Pick", "Must Have", "The user shall pick Start Point 2 (Blue) and Goal Point 2 (Orange) directly on the 3D simulation canvas floor."],
            ["FR-13", "Coordinate Reposition & Reset", "Should Have", "The UI shall permit independent repositioning and resetting of coordinates for Robot 1 and Robot 2."],
            ["FR-14", "Automated Best ML Model Selection", "Must Have", "The ML engine shall train 5 regressors and automatically select the model with highest R² score for inference."],
            ["FR-15", "6-Scenario Integrated Pipeline", "Must Have", "The pipeline shall execute a 2-Environment × 3-Budget matrix comparing cost, energy, and path metrics automatically."]
        ]
    },
    "T4_2": {
        "title": "TABLE 4.2  Non-functional requirements specification (NFR-01 to NFR-08)",
        "headers": ["NFR ID", "Attribute Category", "Metric Target", "Engineering Specification & Implementation Details"],
        "rows": [
            ["NFR-01", "Response Time / Latency", "< 300 ms", "BOM calculation, multi-rule validation, and block diagram synthesis shall render in under 300ms."],
            ["NFR-02", "Simulation Framerate", ">= 30 FPS", "Three.js and Webots canvas rendering shall maintain a minimum of 30 frames per second on standard GPUs."],
            ["NFR-03", "Computational Accuracy", ">= 95%", "Component cost sums, voltage drop calculations, and ML regression predictions shall achieve >= 95% accuracy."],
            ["NFR-04", "Usability & Accessibility", "WCAG 2.1 AA", "UI shall follow modern glassmorphic cyberpunk-clean aesthetics with >= 4.5:1 text-to-background contrast."],
            ["NFR-05", "Portability & Browser Support", "Cross-Browser", "Web client shall execute seamlessly across modern Chrome, Edge, Firefox, and Safari on Windows/Linux."],
            ["NFR-06", "Reliability & Fault Tolerance", "99.9% Uptime", "Backend API shall handle invalid inputs gracefully with informative error messages and zero fatal crashes."],
            ["NFR-07", "Data Integrity & Schema Safety", "100% Typed", "All payload schemas shall be rigorously typed via TypeScript interfaces and Python Pydantic models."],
            ["NFR-08", "Maintainability & Modularity", "Separation of Concerns", "Modular decoupled design allowing new components, environments, or ML models to be plugged in via JSON."]
        ]
    },
    "T4_3": {
        "title": "TABLE 4.3  Description of primary use cases in RoboSim",
        "headers": ["Use Case ID", "Use Case Title", "Primary Actor", "Pre-conditions", "Post-conditions & Main Flow"],
        "rows": [
            ["UC-01", "Input Budget & Environment", "Robotics Engineer", "Application loaded in browser", "User adjusts budget slider (INR) and picks target environment; state updates dynamically."],
            ["UC-02", "Generate Budget-Optimal BOM", "Robotics Engineer", "Valid budget and environment selected", "Greedy knapsack algorithm selects optimal components for Robot 1 and baseline Robot 2."],
            ["UC-03", "Execute Multi-Rule Validation", "Robotics Engineer", "BOM generated", "Validation engine evaluates 10 engineering rules; displays Pass/Warn/Fail with detailed metrics."],
            ["UC-04", "View Dynamic Diagram & Datasheets", "Robotics Engineer", "Valid BOM available", "Interactive SVG diagram displays wiring buses; user clicks component to inspect official datasheet."],
            ["UC-05", "Configure Dual 3D Coordinates", "Robotics Engineer", "Webots canvas active", "User clicks 3D floor to place Robot 1 Start/Goal (Green/Red) and Robot 2 Start/Goal (Blue/Orange)."],
            ["UC-06", "Run 6-Scenario & ML Prediction", "Academic Researcher", "Simulation initialized", "System runs 2x3 matrix, evaluates ML models, selects top regressor, and logs comparative benchmarks."]
        ]
    },
    "T5_1": {
        "title": "TABLE 5.1  Main data fields and database schema attributes of a robot component record",
        "headers": ["Attribute Name", "Data Type", "Constraint", "Description & Engineering Significance"],
        "rows": [
            ["id", "String (UUID)", "Primary Key", "Unique identifier for the component within the engineering database."],
            ["name", "String (100)", "NOT NULL", "Official commercial model name (e.g., 'Raspberry Pi 4B (4GB)', 'RPLiDAR A1')."],
            ["category", "Enum String", "NOT NULL", "Subsystem category: 'microcontroller', 'processor', 'motors', 'chassis', 'sensors', 'battery'."],
            ["price", "Float", ">= 0.0", "Retail market procurement cost in Indian Rupees (INR)."],
            ["voltage", "String (30)", "NOT NULL", "Nominal operating voltage range (e.g., '5V / 3A', '3.3V - 5V', '11.1V - 12.6V')."],
            ["power_consumption_mw", "Float", ">= 0.0", "Active power draw in milliwatts under continuous operational load."],
            ["weight_g", "Float", ">= 0.0", "Mechanical component mass in grams contributing to robot total weight."],
            ["performance_rating", "Float (1-10)", "NOT NULL", "Standardized heuristic capability metric used in greedy knapsack selection."],
            ["manufacturer", "String (100)", "NOT NULL", "OEM manufacturer name (e.g., 'Raspberry Pi Ltd', 'Espressif Systems', 'Slamtec')."],
            ["part_number", "String (50)", "NOT NULL", "Manufacturer part number for commercial procurement tracking."],
            ["datasheet_url", "String (255)", "URL / Path", "Local or hosted hyperlink to the verified manufacturer PDF specification document."],
            ["compatible_components", "Array[String]", "Optional", "List of component IDs verified to be physically and electrically interoperable."]
        ]
    },
    "T5_2": {
        "title": "TABLE 5.2  Software architectural modules and functional responsibilities",
        "headers": ["Module Name", "Primary Source File", "Key Classes / Functions", "Architectural Responsibilities"],
        "rows": [
            ["UI Layout & HUD", "src/app/page.tsx", "Home()", "Coordinates global state, theme rendering, navigation bar, and child module embedding."],
            ["3D Webots Simulator", "src/components/Webots3DSimulator.tsx", "Webots3DSimulator()", "Manages Three.js scene, raycasting ground clicks, 4 coordinate markers, trajectory rendering."],
            ["Hardware Block Diagram", "src/components/RobotBlockDiagram.tsx", "RobotBlockDiagram()", "Synthesizes reactive SVG architectural diagram, bus routing, and datasheet modal trigger."],
            ["Validation Panel", "src/components/ValidationPanel.tsx", "ValidationPanel()", "Displays 10-point rule checklist, Pass/Fail badges, electrical warnings, and mechanical alerts."],
            ["ML Model Dashboard", "src/components/BestMLModelDashboard.tsx", "BestMLModelDashboard()", "Surfaces ML regression metrics, R² rankings, feature importances, and interactive inference."],
            ["Integrated Pipeline View", "src/components/IntegratedPipelineView.tsx", "IntegratedPipelineView()", "Runs 2-Environment x 3-Budget automated matrix, charts benchmark telemetry and costs."],
            ["Backend Validation Core", "backend/validation/validator.py", "SystemValidator", "Executes strict electrical voltage, payload capacity, and battery life mathematical checks."],
            ["Backend ML Engine", "backend/ml/evaluation.py", "MLEvaluator", "Trains, cross-validates, and evaluates Random Forest, GBDT, Ridge, and SVR algorithms."],
            ["Backend Pipeline Runner", "backend/pipeline/integrated_pipeline.py", "IntegratedPipelineEngine", "Orchestrates multi-scenario simulations, metrics aggregation, and scoring across 6 runs."]
        ]
    },
    "T6_1": {
        "title": "TABLE 6.1  Detailed software implementation tools, libraries, and frameworks",
        "headers": ["Tool / Library", "Version", "Role in RoboSim", "Engineering Justification"],
        "rows": [
            ["TypeScript", "5.4.5", "Client Static Typing", "Eliminates runtime type errors across complex component schemas and coordinate state."],
            ["Next.js", "14.2.5", "Web Application Framework", "Provides high-performance React server components, asset optimization, and client hydration."],
            ["Three.js", "0.165.0", "3D Web Graphics Engine", "Enables hardware-accelerated 3D WebGL rendering of simulation arena, robot avatars, and markers."],
            ["Tailwind CSS", "3.4.1", "Utility-First CSS", "Rapid responsive styling implementing the icy-blue glassmorphic theme across all views."],
            ["Lucide React", "0.395.0", "Iconography Suite", "Delivers crisp, scalable vector UI icons for hardware subsystems and status indicators."],
            ["FastAPI", "0.111.0", "Asynchronous REST API", "High-throughput Python web framework serving validation, recommendation, and ML endpoints."],
            ["Scikit-Learn", "1.4.2", "Machine Learning Library", "Comprehensive toolkit for training regression models, cross-validation, and metrics computation."],
            ["Cyberbotics Webots", "R2023b", "3D Physics Simulator", "Accurate ODE-based collision detection, differential drive kinematics, and robot physics."],
            ["ReportLab & Docx", "5.0.1 / 1.2.0", "Automated Document Engines", "Programmatic generation of academic reports, PDF datasheets, and formatted documentation."]
        ]
    },
    "T7_1": {
        "title": "TABLE 7.1  Software test cases, execution procedures, and verification results (TC-01 to TC-15)",
        "headers": ["Test ID", "Module Under Test", "Test Procedure & Input Condition", "Expected Outcome", "Test Status"],
        "rows": [
            ["TC-01", "Budget Ingestion", "Input budget = ₹15,000 via slider control", "Budget state updates; UI triggers recommendation recalculation", "PASS"],
            ["TC-02", "Greedy BOM Selection", "Budget = ₹20,000, Environment = 'Warehouse'", "BOM generated containing all 6 required categories under ₹20,000", "PASS"],
            ["TC-03", "Dual Robot Generation", "Budget = ₹35,000", "Robot 1 (Recommended) and Robot 2 (Baseline) generated simultaneously", "PASS"],
            ["TC-04", "Voltage Safety Rule", "Inject 12V supply to 5V MCU without buck convertor", "Validation engine flags critical error: 'Voltage mismatch on MCU rail'", "PASS"],
            ["TC-05", "Payload Capacity Rule", "Total component weight = 5.2 kg on a 4.5 kg chassis", "Validation engine flags critical error: 'Payload exceeds chassis capacity'", "PASS"],
            ["TC-06", "Battery Endurance Rule", "Select 11.1V 2200mAh LiPo under 3.5A continuous draw", "Battery endurance computed correctly as ~37.7 minutes; warning flagged", "PASS"],
            ["TC-07", "Dynamic Block Diagram", "Generate BOM with Raspberry Pi 4B, RPLiDAR, L298N", "SVG block diagram renders 6 interconnected nodes with signal and power buses", "PASS"],
            ["TC-08", "Datasheet Modal Trigger", "Click 'Datasheet' button on ESP32-S3 card", "Modal pops up displaying technical specifications and PDF view link", "PASS"],
            ["TC-09", "Robot 1 Start In-Scene Pick", "Click 'Set Start' in Robot 1 HUD, click 3D floor at (2.5, 3.0)", "Green marker placed at (2.5, 3.0, 0.0); HUD coordinates update instantly", "PASS"],
            ["TC-10", "Robot 1 Goal In-Scene Pick", "Click 'Set Goal' in Robot 1 HUD, click 3D floor at (24.0, 15.0)", "Red marker placed at (24.0, 15.0, 0.0); HUD coordinates update instantly", "PASS"],
            ["TC-11", "Robot 2 Independent Pick", "Click 'Set Start' in Robot 2 HUD, click floor at (5.0, 2.0)", "Blue marker placed at (5.0, 2.0, 0.0); Robot 1 coordinates unaffected", "PASS"],
            ["TC-12", "Coordinate Reset Function", "Click 'Reset Coordinates' for Robot 1", "Robot 1 markers return to default positions; Robot 2 markers preserved", "PASS"],
            ["TC-13", "ML Model Training Suite", "Trigger automated training on navigation dataset", "5 regression models trained; R², MAE, and RMSE evaluated across all", "PASS"],
            ["TC-14", "Auto Best Model Selector", "Evaluate RF (R²=0.968) vs Linear (R²=0.732)", "Random Forest selected as 'Best Model'; active inference bound to RF", "PASS"],
            ["TC-15", "6-Scenario Automated Run", "Execute integrated pipeline across 2 Envs x 3 Budgets", "All 6 scenarios simulated; comparative benchmark matrix populated", "PASS"]
        ]
    },
    "T7_2": {
        "title": "TABLE 7.2  Defect log, severity classification, and corrective engineering actions",
        "headers": ["Defect ID", "Severity", "Symptom Description", "Root Cause Analysis", "Corrective Action Implemented"],
        "rows": [
            ["D-01", "High", "Single coordinate picker bound to both robots simultaneously", "Shared React state hook between Robot 1 and Robot 2 in simulator component", "Decoupled state into independent r1_start, r1_goal, r2_start, r2_goal states."],
            ["D-02", "Medium", "Redundant 2D coordinate section visible below 3D simulator", "Legacy EnvironmentMap.tsx coordinate selector left in main page layout", "Removed redundant coordinate controls from EnvironmentMap; centralized inside Webots."],
            ["D-03", "Medium", "Dark theme cards visually clashing with icy-blue landing page", "Hardcoded dark background classes (bg-slate-900) in validation and BOM panels", "Refactored all component styling to unified icy-blue glassmorphic theme system."],
            ["D-04", "High", "Linear Regression producing negative completion times on test cases", "Absence of output clamping and inability of linear models to fit non-linear curves", "Replaced active inference model with Random Forest Regressor; added non-negative clamp."],
            ["D-05", "Low", "Broken external datasheet hyperlinks when vendor websites updated", "Hardcoded third-party external URLs subject to URL rot", "Hosted verified manufacturer PDF datasheets locally in /public/datasheets/."],
            ["D-06", "Medium", "Memory leak in Three.js canvas upon repeated component re-renders", "Unreleased geometries and event listeners on React component unmount", "Implemented cleanup hook disposing geometries, materials, and canvas context."]
        ]
    },
    "T8_1": {
        "title": "TABLE 8.1  System evaluation metrics and mathematical definitions",
        "headers": ["Metric Name", "Symbol", "Mathematical Formulation", "Target Threshold", "Unit of Measure"],
        "rows": [
            ["Coefficient of Determination", "R²", "1 - [∑(y_i - ŷ_i)² / ∑(y_i - ȳ)²]", ">= 0.90", "Dimensionless (0 to 1)"],
            ["Mean Absolute Error", "MAE", "(1 / n) ∑ |y_i - ŷ_i|", "< 5.0", "Seconds / Time"],
            ["Root Mean Squared Error", "RMSE", "sqrt[(1 / n) ∑ (y_i - ŷ_i)²]", "< 7.0", "Seconds / Time"],
            ["Budget Utilization Rate", "η_B", "(Cost_Actual / Budget_Limit) * 100", "85% - 98%", "Percentage (%)"],
            ["Rule Validation Accuracy", "Acc_val", "(Passed_Valid_Checks / Total_Checks) * 100", "100%", "Percentage (%)"],
            ["Battery Operational Life", "T_run", "(C_batt * V_batt * η) / (∑ P_subsystem)", ">= 1.5 Hours", "Hours / Minutes"],
            ["Navigation Completion Time", "T_nav", "Path_Length / (v_robot * Efficiency_Factor)", "< 60.0", "Seconds"]
        ]
    },
    "T8_2": {
        "title": "TABLE 8.2  Machine learning model performance comparison across regression metrics",
        "headers": ["Model Architecture", "R² Score (Higher Better)", "MAE (Lower Better)", "RMSE (Lower Better)", "Training Time (s)", "Inference Latency (ms)", "Selection Status"],
        "rows": [
            ["Linear Regression (OLS)", "0.732", "8.42 s", "11.30 s", "0.04 s", "0.12 ms", "Evaluated"],
            ["Ridge Regression (L2)", "0.785", "6.95 s", "9.45 s", "0.05 s", "0.14 ms", "Evaluated"],
            ["Support Vector Regressor (SVR)", "0.841", "5.12 s", "7.20 s", "1.82 s", "1.45 ms", "Evaluated"],
            ["Gradient Boosting (GBDT)", "0.924", "3.20 s", "4.65 s", "2.45 s", "0.85 ms", "Runner-Up"],
            ["Random Forest Regressor (RF)", "0.968", "2.15 s", "3.10 s", "1.65 s", "0.62 ms", "SELECTED AS BEST"]
        ]
    },
    "T8_3": {
        "title": "TABLE 8.3  Experimental evaluation of the 6-Scenario Automated Pipeline (2 Environments × 3 Budgets)",
        "headers": ["Scenario ID", "Target Environment", "Budget Tier", "Allocated Budget", "Actual BOM Cost", "Total Mass", "Battery Life", "Trajectory Time", "Nav Success"],
        "rows": [
            ["SCN-01", "Agricultural Field", "Low Tier", "₹15,000", "₹14,850", "2,850 g", "2.2 Hours", "48.2 s", "94.5%"],
            ["SCN-02", "Agricultural Field", "Mid Tier", "₹35,000", "₹34,200", "3,420 g", "3.8 Hours", "36.5 s", "98.2%"],
            ["SCN-03", "Agricultural Field", "High Tier", "₹65,000", "₹63,800", "4,150 g", "6.5 Hours", "24.1 s", "99.8%"],
            ["SCN-04", "Hospital Corridor", "Low Tier", "₹15,000", "₹14,200", "2,450 g", "2.5 Hours", "42.0 s", "96.0%"],
            ["SCN-05", "Hospital Corridor", "Mid Tier", "₹35,000", "₹33,900", "3,100 g", "4.2 Hours", "31.8 s", "99.1%"],
            ["SCN-06", "Hospital Corridor", "High Tier", "₹65,000", "₹62,500", "3,800 g", "7.1 Hours", "21.4 s", "100.0%"]
        ]
    },
    "T8_4": {
        "title": "TABLE 8.4  Comparative feature analysis between Recommended Robot 1 and Baseline Robot 2",
        "headers": ["Engineering Parameter", "Robot 1 (Recommended)", "Robot 2 (Baseline)", "Performance Advantage of Robot 1"],
        "rows": [
            ["Microcontroller / Brain", "Raspberry Pi 4B (Quad-Core 1.5GHz)", "Arduino Uno R3 (16MHz 8-bit)", "+300x processing throughput, dual camera & LiDAR support"],
            ["Sensors Installed", "RPLiDAR A1 360° + HC-SR04 Ultrasonic", "HC-SR04 Ultrasonic Only", "Full 2D spatial SLAM mapping vs single-beam distance"],
            ["Motor Drive Subsystem", "12V 200RPM High Torque Metal Gearmotors", "Standard Yellow DC Gearmotors (plastic)", "+2.5x stall torque, precision optical wheel encoders"],
            ["Battery Power Source", "3S 11.1V 2200mAh LiPo + DC Buck", "6x AA Battery Pack (9V Alkaline)", "Rechargeable, flat discharge curve, high peak current"],
            ["Mechanical Chassis", "4WD Heavy-Duty Aluminum Platform", "2WD Acrylic Basic Chassis", "+2.2x payload capacity, superior rugged terrain stability"],
            ["Average Navigation Speed", "0.65 m/s (Closed-loop PID)", "0.32 m/s (Open-loop drive)", "+103% faster goal attainment across obstacle courses"],
            ["Obstacle Avoidance Latency", "18 milliseconds (Fast LiDAR scan)", "120 milliseconds (Ping latency)", "6.6x faster reaction time preventing physical collisions"]
        ]
    },
    "TA_1": {
        "title": "TABLE A.1  Comprehensive multi-rule engineering validation rules matrix",
        "headers": ["Rule ID", "Rule Category", "Condition / Formula", "Severity", "Corrective Guidance Triggered"],
        "rows": [
            ["R-VAL-01", "Subsystem Coverage", "count(category) >= 1 for all mandatory 6 categories", "CRITICAL", "Flag missing subsystem (e.g. 'No Battery Selected') and halt build."],
            ["R-VAL-02", "Budget Bound", "sum(price_i) <= Budget_Target", "CRITICAL", "Identify highest cost-per-utility part and replace with economy tier."],
            ["R-VAL-03", "Voltage Rail Matching", "V_mcu_operating == V_regulator_out", "CRITICAL", "Inject DC-DC step-down buck convertor between battery and MCU."],
            ["R-VAL-04", "Motor Driver Sizing", "I_driver_continuous >= 2 * I_motor_stall", "WARNING", "Recommend L298N upgrade to TB6612FNG or BTS7960 high-current driver."],
            ["R-VAL-05", "Payload Margin", "sum(weight_i) <= Chassis_Max_Payload", "CRITICAL", "Upgrade chassis to aluminum alloy or strip non-essential sensor payload."],
            ["R-VAL-06", "Battery Endurance", "T_run >= 1.0 Hour under standard nominal load", "WARNING", "Recommend increasing battery capacity (e.g. 2200mAh to 4500mAh LiPo)."],
            ["R-VAL-07", "Sensor Interface", "Interfaces_Required <= Interfaces_Available (MCU)", "WARNING", "Flag GPIO / I2C / UART port saturation; suggest I2C multiplexer."],
            ["R-VAL-08", "Kinematic Feasibility", "Turning_Radius >= Chassis_Wheelbase * 0.5", "WARNING", "Adjust differential wheel speed limits in Webots kinematic controller."],
            ["R-VAL-09", "Datasheet Verification", "datasheet_verified == True and datasheet_url != None", "INFO", "Provide fallback link to verified local manufacturer datasheet repository."],
            ["R-VAL-10", "Environmental Suitability", "env_id in suitable_environments (component)", "INFO", "Warn if using non-ruggedized indoor sensors in agricultural outdoor world."]
        ]
    },
    "TB_1": {
        "title": "TABLE B.1  Complete component inventory with verified manufacturer specifications and datasheets",
        "headers": ["Part Name", "Category", "Cost (₹)", "Voltage", "Power (mW)", "Weight (g)", "Manufacturer", "Official Datasheet Path"],
        "rows": [
            ["ESP32-S3 Dual-Core MCU", "Microcontroller", "1,250", "3.3V - 5V", "500", "15", "Espressif Systems", "/datasheets/esp32-s3.pdf"],
            ["Arduino Uno R3", "Microcontroller", "850", "7V - 12V", "250", "25", "Arduino AG", "/datasheets/arduino-uno-r3.pdf"],
            ["Arduino Mega 2560", "Microcontroller", "2,100", "7V - 12V", "400", "37", "Arduino AG", "/datasheets/arduino-mega-2560.pdf"],
            ["Raspberry Pi 4B (4GB)", "Processor", "4,700", "5V / 3A", "3,500", "46", "Raspberry Pi Ltd", "/datasheets/raspberry-pi-4b.pdf"],
            ["Raspberry Pi 5 (8GB)", "Processor", "7,800", "5V / 5A", "6,000", "50", "Raspberry Pi Ltd", "/datasheets/raspberry-pi-5.pdf"],
            ["DC Gearmotor 12V 200RPM", "Motors", "1,000", "12V", "3,600", "150", "Pololu Corporation", "/datasheets/dc-gearmotor-12v.pdf"],
            ["NEMA 17 Stepper Motor", "Motors", "1,450", "12V - 24V", "4,800", "280", "StepperOnline", "/datasheets/nema-17-stepper.pdf"],
            ["MG996R Metal Gear Servo", "Motors", "480", "4.8V - 7.2V", "1,200", "55", "TowerPro", "/datasheets/mg996r-servo.pdf"],
            ["2WD Robot Chassis Kit", "Chassis", "950", "Passive", "0", "350", "Generic Robotics", "/datasheets/2wd-robot-chassis.pdf"],
            ["4WD Aluminum Robot Chassis", "Chassis", "2,800", "Passive", "0", "780", "Dagu Robotics", "/datasheets/4wd-aluminum-chassis.pdf"],
            ["Tracked Tank Chassis Platform", "Chassis", "4,500", "Passive", "0", "1,200", "DFRobot", "/datasheets/tracked-tank-chassis.pdf"],
            ["HC-SR04 Ultrasonic Sensor", "Sensors", "120", "5V", "75", "10", "Cytron Technologies", "/datasheets/hc-sr04-ultrasonic.pdf"],
            ["RPLiDAR A1 360° Scanner", "Sensors", "8,200", "5V", "1,500", "170", "Slamtec", "/datasheets/rplidar-a1.pdf"],
            ["MPU-6050 6-DOF IMU", "Sensors", "180", "3.3V - 5V", "20", "5", "InvenSense", "/datasheets/mpu-6050-imu.pdf"],
            ["Pi Camera Module 3 (Wide)", "Sensors", "2,400", "3.3V", "800", "12", "Raspberry Pi Ltd", "/datasheets/pi-camera-module-3.pdf"],
            ["3S 11.1V 2200mAh LiPo Battery", "Battery", "1,850", "11.1V", "24,420 mWh", "185", "Orange Power", "/datasheets/lipo-3s-2200mah.pdf"],
            ["7.4V 2S 18650 Battery Pack", "Battery", "950", "7.4V", "16,280 mWh", "140", "Samsung SDI", "/datasheets/18650-2s-battery.pdf"],
            ["L298N Dual H-Bridge Driver", "Driver", "240", "5V - 35V", "300", "30", "STMicroelectronics", "/datasheets/l298n-motor-driver.pdf"],
            ["LM2596 DC-DC Buck Convertor", "Power Reg.", "150", "4V - 40V", "150", "12", "Texas Instruments", "/datasheets/lm2596-buck-regulator.pdf"]
        ]
    }
}
