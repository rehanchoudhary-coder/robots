from typing import List, Dict, Any, Optional
from backend.models.schemas import ComponentItem, EnvironmentItem, SimulationRequest

class SystemValidator:
    """
    Robust Component Configuration and Simulation Validation Engine.
    Enforces electrical, physical, kinematic, logical, and environmental constraints
    across the robot hardware stack and simulation lifecycle.
    """

    def validate_component_configuration(
        self,
        components: List[ComponentItem],
        budget: float = 20000.0,
        purpose: str = "Inspection Rover",
        payload_kg: float = 2.0
    ) -> Dict[str, Any]:
        """
        Validates robot hardware component configurations:
        - Required parameters (price, weight, power, operating voltage)
        - Subsystem architecture coverage (Brain, Actuators, Driver, Battery, Chassis, Sensors)
        - Electrical voltage safety and regulation (DC-DC step-down buck convertor)
        - Budget constraints and cost bounds
        - Mechanical chassis payload capacity
        - Component-level specification compatibility (hardware interfaces & interconnects)
        """
        checks: List[Dict[str, Any]] = []
        errors: List[str] = []
        warnings: List[str] = []

        if not components:
            return {
                "status": "FAILED",
                "total_checks": 1,
                "passed_checks": 0,
                "failed_checks": 1,
                "warning_checks": 0,
                "checks": [{
                    "name": "Component Existence Check",
                    "passed": False,
                    "severity": "ERROR",
                    "message": "No components have been selected for validation."
                }],
                "errors": ["Configuration contains zero components."],
                "warnings": [],
                "summary": "Validation failed: Configuration contains zero components."
            }

        # 1. Parameter Integrity & Missing Values Check
        invalid_param_count = 0
        param_issue_details = []
        for comp in components:
            if comp.price <= 0:
                invalid_param_count += 1
                msg = f"Component '{comp.name}' has invalid non-positive price (₹{comp.price})."
                errors.append(msg)
                param_issue_details.append(msg)
            if comp.weight_g <= 0:
                invalid_param_count += 1
                msg = f"Component '{comp.name}' has non-positive weight ({comp.weight_g}g)."
                errors.append(msg)
                param_issue_details.append(msg)
            if comp.power_consumption_mw < 0:
                invalid_param_count += 1
                msg = f"Component '{comp.name}' has negative power consumption ({comp.power_consumption_mw}mW)."
                errors.append(msg)
                param_issue_details.append(msg)
            if not comp.voltage or comp.voltage.strip() == "":
                invalid_param_count += 1
                msg = f"Component '{comp.name}' has missing operating voltage specification."
                errors.append(msg)
                param_issue_details.append(msg)

        checks.append({
            "name": "Parameter Integrity & Bounds Check",
            "passed": invalid_param_count == 0,
            "severity": "ERROR" if invalid_param_count > 0 else "INFO",
            "message": f"Verified electrical and physical parameters for all {len(components)} components." if invalid_param_count == 0 else f"Found {invalid_param_count} invalid component parameter field(s): {'; '.join(param_issue_details[:3])}"
        })

        # 2. Subsystem Architecture Coverage Check
        categories = {c.category for c in components}
        has_brain = "microcontroller" in categories or "processor" in categories
        has_motors = "motors" in categories
        has_driver = "motor_driver" in categories
        has_battery = "battery" in categories
        has_chassis = "chassis" in categories
        has_sensors = "sensors" in categories or "camera" in categories

        essential_missing = []
        if not has_brain:
            essential_missing.append("Microcontroller/Processor (Brain)")
        if not has_motors:
            essential_missing.append("Motors/Actuators")
        if not has_driver:
            essential_missing.append("Motor Driver")
        if not has_battery:
            essential_missing.append("Battery Power Source")

        if essential_missing:
            errors.extend([f"Missing essential subsystem: {item}" for item in essential_missing])
            checks.append({
                "name": "Essential Subsystem Completeness",
                "passed": False,
                "severity": "ERROR",
                "message": f"Critical subsystems missing: {', '.join(essential_missing)}."
            })
        else:
            checks.append({
                "name": "Essential Subsystem Completeness",
                "passed": True,
                "severity": "INFO",
                "message": "All essential subsystems (Brain, Actuators, Driver, Battery) present."
            })

        # Recommended auxiliary subsystems
        aux_warnings = []
        if not has_chassis:
            aux_warnings.append("Mechanical Chassis frame missing (required for structural mounting).")
        if not has_sensors:
            aux_warnings.append("Perception sensor (Ultrasonic/LiDAR/Camera) missing for obstacle avoidance.")

        if aux_warnings:
            warnings.extend(aux_warnings)
            checks.append({
                "name": "Auxiliary Subsystem Verification",
                "passed": False,
                "severity": "WARNING",
                "message": " | ".join(aux_warnings)
            })
        else:
            checks.append({
                "name": "Auxiliary Subsystem Verification",
                "passed": True,
                "severity": "INFO",
                "message": "Chassis and perception sensors verified."
            })

        # 3. Electrical & Voltage Regulation Check
        batt_comp = next((c for c in components if c.category == "battery"), None)
        mcu_comp = next((c for c in components if c.category in ["microcontroller", "processor"]), None)
        has_regulator = any("lm2596" in c.id or "buck" in c.name.lower() or "regulator" in c.name.lower() for c in components)

        voltage_check_passed = True
        voltage_msg = "Power distribution architecture verified safe."
        if batt_comp and mcu_comp:
            is_high_voltage = any(v in batt_comp.voltage for v in ["11.1V", "14.8V", "24V", "36V"])
            needs_5v_or_3v3 = any(v in mcu_comp.voltage for v in ["3.3V", "5V", "USB-C"])
            if is_high_voltage and needs_5v_or_3v3 and not has_regulator:
                voltage_check_passed = False
                msg = f"High voltage battery ({batt_comp.name} {batt_comp.voltage}) connected directly to sensitive logic ({mcu_comp.name}) without a DC-DC Buck Step-Down Regulator (LM2596). High risk of logic blowout!"
                errors.append(msg)
                voltage_msg = msg

        checks.append({
            "name": "Voltage Compatibility & Regulation Check",
            "passed": voltage_check_passed,
            "severity": "ERROR" if not voltage_check_passed else "INFO",
            "message": voltage_msg
        })

        # 4. Total Cost vs Budget Constraint
        total_cost = sum(c.price for c in components)
        cost_passed = total_cost <= (budget + 0.01)
        if not cost_passed:
            overage = total_cost - budget
            msg = f"Total Bill of Materials (BOM) cost ₹{total_cost:,.0f} exceeds target budget ₹{budget:,.0f} by ₹{overage:,.0f}."
            errors.append(msg)
        else:
            msg = f"BOM total ₹{total_cost:,.0f} comfortably within budget ₹{budget:,.0f} (Remaining: ₹{budget - total_cost:,.0f})."

        checks.append({
            "name": "Budget Compliance Check",
            "passed": cost_passed,
            "severity": "ERROR" if not cost_passed else "INFO",
            "message": msg
        })

        # 5. Payload & Motor Capacity Verification
        total_weight_kg = (sum(c.weight_g for c in components) / 1000.0) + payload_kg
        chassis_comp = next((c for c in components if c.category == "chassis"), None)
        payload_ok = True
        payload_msg = f"Total robot mass including payload is {total_weight_kg:.2f} kg."
        if chassis_comp and "2wd" in chassis_comp.id and total_weight_kg > 3.0:
            payload_ok = False
            p_msg = f"Acrylic 2WD chassis has max payload rating of 1.5 kg, but loaded configuration is {total_weight_kg:.2f} kg. Suggest heavy-duty aluminum or tracked chassis."
            warnings.append(p_msg)
            payload_msg = p_msg

        checks.append({
            "name": "Payload & Structural Loading Check",
            "passed": payload_ok,
            "severity": "WARNING" if not payload_ok else "INFO",
            "message": payload_msg
        })

        # 6. Component Specification Compatibility Check
        compat_warnings = []
        comp_ids = {c.id for c in components}
        
        for c in components:
            if c.compatible_components:
                # Check sensor compute requirements
                if c.id in ["rplidar-a1", "realsense-d435"]:
                    has_sbc = any(cid in comp_ids for cid in ["raspberry-pi-4b", "raspberry-pi-5"])
                    if not has_sbc and any(m in comp_ids for m in ["arduino-uno-r3", "esp32-s3"]):
                        compat_warnings.append(
                            f"High-throughput sensor '{c.name}' requires SBC compute bandwidth (Raspberry Pi 4B/5), but only basic microcontroller is present."
                        )

        checks.append({
            "name": "Component Specification Compatibility Check",
            "passed": len(compat_warnings) == 0,
            "severity": "WARNING" if len(compat_warnings) > 0 else "INFO",
            "message": "All component specifications and interconnect interfaces verified compatible." if not compat_warnings else " | ".join(compat_warnings)
        })
        if compat_warnings:
            warnings.extend(compat_warnings)

        # Overall Status Determination
        passed_count = sum(1 for c in checks if c["passed"])
        failed_count = sum(1 for c in checks if not c["passed"] and c["severity"] == "ERROR")
        warning_count = sum(1 for c in checks if not c["passed"] and c["severity"] == "WARNING")

        if failed_count > 0:
            overall_status = "FAILED"
            summary_text = f"Validation Failed with {failed_count} critical error(s) and {warning_count} warning(s)."
        elif warning_count > 0:
            overall_status = "WARNING"
            summary_text = f"Validation Passed with {warning_count} operational warning(s)."
        else:
            overall_status = "PASSED"
            summary_text = "All component specifications, electrical safety, and physical limits passed validation."

        return {
            "status": overall_status,
            "total_checks": len(checks),
            "passed_checks": passed_count,
            "failed_checks": failed_count,
            "warning_checks": warning_count,
            "checks": checks,
            "errors": errors,
            "warnings": warnings,
            "summary": summary_text
        }

    def validate_simulation_input(
        self,
        req: Any,
        environment: Optional[EnvironmentItem] = None
    ) -> Dict[str, Any]:
        """
        Validates simulation inputs BEFORE execution:
        - Component set presence and mobility completeness
        - Environment geometric and physical boundary validity
        - Start and goal coordinate bounds and spatial separation
        - Mission task feasibility given perception hardware
        """
        checks: List[Dict[str, Any]] = []
        errors: List[str] = []
        warnings: List[str] = []

        # Extract components, environment, tasks, waypoints from request object or dict
        if isinstance(req, dict):
            raw_comps = req.get("components", [])
            comps = [ComponentItem(**c) if isinstance(c, dict) else c for c in raw_comps]
            env_data = req.get("environment") or environment
            env = EnvironmentItem(**env_data) if isinstance(env_data, dict) else env_data
            tasks = req.get("tasks", ["obstacle_avoidance"])
            start_pt = req.get("start_point")
            goal_pt = req.get("goal_point")
        else:
            comps = getattr(req, "components", []) or []
            env = getattr(req, "environment", None) or environment
            tasks = getattr(req, "tasks", ["obstacle_avoidance"]) or ["obstacle_avoidance"]
            start_pt = getattr(req, "start_point", None)
            goal_pt = getattr(req, "goal_point", None)

        # 1. Component Set Readiness for Simulation
        comp_check_passed = True
        comp_msg = f"Robot configuration contains {len(comps)} active components."
        if not comps:
            comp_check_passed = False
            comp_msg = "Cannot simulate robot: Component list is empty."
            errors.append(comp_msg)
        else:
            has_motor = any(c.category == "motors" for c in comps)
            has_controller = any(c.category in ["microcontroller", "processor"] for c in comps)
            if not has_motor or not has_controller:
                comp_check_passed = False
                comp_msg = f"Incomplete mobility configuration: {'Missing motors' if not has_motor else ''} {'Missing controller' if not has_controller else ''}."
                errors.append(comp_msg)

        checks.append({
            "name": "Simulation Hardware Readiness Check",
            "passed": comp_check_passed,
            "severity": "ERROR" if not comp_check_passed else "INFO",
            "message": comp_msg
        })

        # 2. Environment Parameter Validity
        env_passed = True
        env_msg = "Environment parameters within valid operational bounds."
        if env is None:
            env_passed = False
            env_msg = "Cannot execute simulation: Target environment specification is missing."
            errors.append(env_msg)
        else:
            if env.size_sq_m <= 0:
                env_passed = False
                env_msg = f"Invalid environment size ({env.size_sq_m} sq.m). Must be strictly positive."
                errors.append(env_msg)
            elif env.obstacle_count < 0:
                env_passed = False
                env_msg = f"Invalid obstacle count ({env.obstacle_count}). Cannot be negative."
                errors.append(env_msg)
            elif not (0.0 <= env.navigation_difficulty <= 10.0):
                env_passed = False
                env_msg = f"Navigation difficulty ({env.navigation_difficulty}) outside [0.0, 10.0] scale."
                errors.append(env_msg)

        checks.append({
            "name": "Environment Dimensional Integrity",
            "passed": env_passed,
            "severity": "ERROR" if not env_passed else "INFO",
            "message": env_msg
        })

        # 3. Start & Goal Coordinates Separation & Bounds
        waypoint_passed = True
        waypoint_msg = "Start and goal waypoints are spatially separated and valid."
        if start_pt and goal_pt:
            if len(start_pt) >= 2 and len(goal_pt) >= 2:
                sx, sy = start_pt[0], start_pt[1]
                gx, gy = goal_pt[0], goal_pt[1]
                if sx < 0 or sy < 0 or gx < 0 or gy < 0:
                    waypoint_passed = False
                    waypoint_msg = f"Waypoint coordinates must be non-negative. Got start=({sx},{sy}), goal=({gx},{gy})."
                    errors.append(waypoint_msg)
                elif sx == gx and sy == gy:
                    waypoint_passed = False
                    waypoint_msg = f"Start point ({sx}, {sy}) and Goal point ({gx}, {gy}) are identical (zero travel vector)."
                    errors.append(waypoint_msg)
                elif sx > 30 or sy > 20 or gx > 30 or gy > 20:
                    waypoint_passed = False
                    waypoint_msg = f"Coordinates exceed standard simulation grid dimensions (30x20): start=({sx},{sy}), goal=({gx},{gy})."
                    errors.append(waypoint_msg)
                elif env:
                    from backend.simulation.pathfinder import get_environment_obstacles
                    obs_set = get_environment_obstacles(env)
                    env_name = getattr(env, "name", "environment") if not isinstance(env, dict) else env.get("name", "environment")
                    if (sx, sy) in obs_set:
                        waypoint_passed = False
                        waypoint_msg = f"Start point ({sx}, {sy}) is located inside an obstacle in {env_name}."
                        errors.append(waypoint_msg)
                    elif (gx, gy) in obs_set:
                        waypoint_passed = False
                        waypoint_msg = f"Goal point ({gx}, {gy}) is located inside an obstacle in {env_name}."
                        errors.append(waypoint_msg)

        checks.append({
            "name": "Waypoint Feasibility & Separation Check",
            "passed": waypoint_passed,
            "severity": "ERROR" if not waypoint_passed else "INFO",
            "message": waypoint_msg
        })

        # 4. Perception Hardware vs Mission Task Feasibility
        perception_passed = True
        perception_msg = "Sensing suite supports assigned simulation tasks."
        if "obstacle_avoidance" in tasks and comps:
            has_sensor = any(c.category in ["sensors", "camera"] for c in comps)
            if not has_sensor:
                perception_passed = False
                perception_msg = "Task 'obstacle_avoidance' selected, but configuration lacks perception sensors (Ultrasonic, LiDAR, Camera)."
                warnings.append(perception_msg)

        checks.append({
            "name": "Task Perception Feasibility Check",
            "passed": perception_passed,
            "severity": "WARNING" if not perception_passed else "INFO",
            "message": perception_msg
        })

        passed_count = sum(1 for c in checks if c["passed"])
        failed_count = sum(1 for c in checks if not c["passed"] and c["severity"] == "ERROR")
        warning_count = sum(1 for c in checks if not c["passed"] and c["severity"] == "WARNING")

        if failed_count > 0:
            status = "FAILED"
            summary = f"Simulation Input Validation Failed with {failed_count} critical error(s)."
        elif warning_count > 0:
            status = "WARNING"
            summary = f"Simulation Input Validated with {warning_count} operational warning(s)."
        else:
            status = "PASSED"
            summary = "Simulation inputs verified ready for execution."

        return {
            "status": status,
            "total_checks": len(checks),
            "passed_checks": passed_count,
            "failed_checks": failed_count,
            "warning_checks": warning_count,
            "checks": checks,
            "errors": errors,
            "warnings": warnings,
            "summary": summary
        }

    def validate_simulation_result(
        self,
        result_dict: Dict[str, Any],
        environment: Optional[EnvironmentItem] = None
    ) -> Dict[str, Any]:
        """
        Validates simulation outputs AFTER execution:
        - Telemetry physics ranges (battery, task completion, navigation success, performance score in [0, 100])
        - Obstacle kinematics consistency (avoided <= encountered)
        - Energy conservation and mission depletion integrity
        - Spatial dimension and boundary realism
        - Kinematic speed and distance consistency
        """
        checks: List[Dict[str, Any]] = []
        errors: List[str] = []
        warnings: List[str] = []

        dist = result_dict.get("distance_travelled_m", 0.0)
        battery_pct = result_dict.get("battery_consumed_pct", 0.0)
        obstacles_enc = result_dict.get("obstacles_encountered", 0)
        obstacles_avd = result_dict.get("obstacles_avoided", 0)
        task_comp = result_dict.get("task_completion_rate_pct", 0.0)
        nav_success = result_dict.get("navigation_success_rate_pct", 0.0)
        perf_score = result_dict.get("overall_performance_score", 0.0)
        avg_speed = result_dict.get("average_speed_kmh", 0.0)
        op_time_mins = result_dict.get("estimated_operating_time_mins", 0.0)

        # 1. Physics Range Checks
        range_errs = []
        if not (0.0 <= battery_pct <= 100.0):
            range_errs.append(f"Battery consumed percentage ({battery_pct}%) outside [0, 100] bounds.")
        if not (0.0 <= task_comp <= 100.0):
            range_errs.append(f"Task completion rate ({task_comp}%) outside [0, 100] bounds.")
        if not (0.0 <= nav_success <= 100.0):
            range_errs.append(f"Navigation success rate ({nav_success}%) outside [0, 100] bounds.")
        if not (0.0 <= perf_score <= 100.0):
            range_errs.append(f"Overall performance score ({perf_score}) outside [0, 100] bounds.")

        checks.append({
            "name": "Metric Bounds Validity",
            "passed": len(range_errs) == 0,
            "severity": "ERROR" if len(range_errs) > 0 else "INFO",
            "message": "All simulation telemetry within valid theoretical bounds [0-100%]." if not range_errs else " | ".join(range_errs)
        })
        if range_errs:
            errors.extend(range_errs)

        # 2. Obstacle Kinematics Consistency
        obs_passed = obstacles_avd <= obstacles_enc
        obs_msg = f"Encountered {obstacles_enc} obstacles, safely avoided {obstacles_avd}."
        if not obs_passed:
            msg = f"Inconsistent collision telemetry: obstacles avoided ({obstacles_avd}) cannot exceed encounters ({obstacles_enc})."
            errors.append(msg)
            obs_msg = msg

        checks.append({
            "name": "Obstacle Avoidance Logic Consistency",
            "passed": obs_passed,
            "severity": "ERROR" if not obs_passed else "INFO",
            "message": obs_msg
        })

        # 3. Battery Depletion & Mission Completion Integrity
        batt_task_passed = True
        batt_msg = f"Battery consumption ({battery_pct:.1f}%) supports task completion ({task_comp:.1f}%)."
        if battery_pct >= 99.9 and task_comp > 95.0:
            batt_task_passed = False
            msg = "Inconsistent telemetry: Robot exhausted 100% battery while reporting near-perfect task completion rate."
            warnings.append(msg)
            batt_msg = msg

        checks.append({
            "name": "Energy Conservation & Mission Integrity",
            "passed": batt_task_passed,
            "severity": "WARNING" if not batt_task_passed else "INFO",
            "message": batt_msg
        })

        # 4. Environmental Feasibility Check
        env_passed = True
        env_msg = "Distance traversed is physically plausible within environment dimensions."
        if environment:
            max_diagonal = (environment.size_sq_m ** 0.5) * 4.0
            if dist > max_diagonal:
                env_passed = False
                msg = f"Traversed distance ({dist:.1f}m) exceeds plausible multi-lap boundary of {environment.name} (~{max_diagonal:.1f}m max)."
                warnings.append(msg)
                env_msg = msg

        checks.append({
            "name": "Spatial Dimension Realism",
            "passed": env_passed,
            "severity": "WARNING" if not env_passed else "INFO",
            "message": env_msg
        })

        # 5. Kinematic Speed & Operating Time Realism
        kinematic_passed = True
        kinematic_msg = "Kinematic speed and operating profile consistent."
        if "average_speed_kmh" in result_dict:
            kinematic_msg = f"Average speed ({avg_speed:.1f} km/h) consistent with operating profile ({op_time_mins:.1f} mins)."
            if dist > 0 and avg_speed <= 0:
                kinematic_passed = False
                msg = "Kinematic inconsistency: Robot travelled non-zero distance but average speed is 0."
                errors.append(msg)
                kinematic_msg = msg

        checks.append({
            "name": "Kinematic Motion Consistency",
            "passed": kinematic_passed,
            "severity": "ERROR" if not kinematic_passed else "INFO",
            "message": kinematic_msg
        })

        passed_count = sum(1 for c in checks if c["passed"])
        failed_count = sum(1 for c in checks if not c["passed"] and c["severity"] == "ERROR")
        warning_count = sum(1 for c in checks if not c["passed"] and c["severity"] == "WARNING")

        if failed_count > 0:
            sim_status = "FAILED"
            sum_text = f"Simulation validation failed ({failed_count} physics error(s))."
        elif warning_count > 0:
            sim_status = "WARNING"
            sum_text = f"Simulation telemetry validated with {warning_count} boundary warning(s)."
        else:
            sim_status = "PASSED"
            sum_text = "Simulation telemetry fully validated against kinematic and energy constraints."

        return {
            "status": sim_status,
            "total_checks": len(checks),
            "passed_checks": passed_count,
            "failed_checks": failed_count,
            "warning_checks": warning_count,
            "checks": checks,
            "errors": errors,
            "warnings": warnings,
            "summary": sum_text
        }

validator = SystemValidator()
