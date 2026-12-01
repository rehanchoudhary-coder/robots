from typing import List, Dict, Any, Optional
from backend.models.schemas import ComponentItem

class RobotBlockDiagramGenerator:
    """
    Generates a functional block diagram representation of the robot's hardware architecture,
    showing subsystems, component blocks, directed signal/power flow edges, missing subsystems,
    and electrical interface compatibility.
    """

    def generate_diagram(self, components: List[ComponentItem]) -> Dict[str, Any]:
        """
        Dynamically constructs robot hardware architecture block diagram based on actual
        selected components. Identifies power distribution, control PWM, sensor buses,
        telemetry channels, mechanical mounting, and missing/disconnected subsystems.
        """
        subsystems: Dict[str, Dict[str, Any]] = {
            "power": {
                "id": "power",
                "name": "Battery & Power Supply",
                "color": "#F59E0B",
                "icon": "⚡",
                "description": "DC battery cells, power distribution rails, BMS, and buck regulators",
                "components": []
            },
            "control": {
                "id": "control",
                "name": "Brain & Main Controller",
                "color": "#3B82F6",
                "icon": "🧠",
                "description": "Microcontrollers, single-board computers, and embedded logic",
                "components": []
            },
            "sensors": {
                "id": "sensors",
                "name": "Sensors & Perception",
                "color": "#10B981",
                "icon": "👁️",
                "description": "Ultrasonic rangefinders, 2D LiDAR, vision cameras, and IMUs",
                "components": []
            },
            "driver": {
                "id": "driver",
                "name": "Motor Driver & Power Stage",
                "color": "#6366F1",
                "icon": "🎛️",
                "description": "H-Bridge motor drivers, MOSFET switches, and stepper controllers",
                "components": []
            },
            "actuators": {
                "id": "actuators",
                "name": "Motors & Actuators",
                "color": "#EC4899",
                "icon": "⚙️",
                "description": "DC geared motors, BLDC drive motors, and servo actuators",
                "components": []
            },
            "communication": {
                "id": "communication",
                "name": "Communication Modules",
                "color": "#8B5CF6",
                "icon": "📡",
                "description": "Bluetooth, Wi-Fi, and long-range LoRa RF transceivers",
                "components": []
            },
            "chassis": {
                "id": "chassis",
                "name": "Mechanical Structure & Chassis",
                "color": "#64748B",
                "icon": "🚗",
                "description": "Robotic frame, drive tracks, wheels, and mounting plates",
                "components": []
            },
            "peripherals": {
                "id": "peripherals",
                "name": "Displays & Auxiliary Modules",
                "color": "#0EA5E9",
                "icon": "🔌",
                "description": "OLED visual displays, relays, and auxiliary interfaces",
                "components": []
            }
        }

        nodes = []
        edges = []

        mcu_comp = None
        sbc_comp = None
        driver_comp = None
        battery_comp = None
        regulator_comp = None
        motors_list = []
        sensors_list = []
        comm_list = []
        chassis_comp = None

        # 1. Categorize Components into Subsystems & Nodes
        for c in components:
            cat = c.category
            node = {
                "id": c.id,
                "name": c.name,
                "category": c.category,
                "voltage": c.voltage or "5V",
                "power_mw": c.power_consumption_mw,
                "manufacturer": getattr(c, "manufacturer", "Standard"),
                "part_number": getattr(c, "part_number", c.id.upper()),
                "weight_g": getattr(c, "weight_g", 50.0)
            }

            if cat == "battery" or "bms" in c.id:
                subsystems["power"]["components"].append(node)
                if cat == "battery" and not battery_comp:
                    battery_comp = c
            elif cat in ["peripherals"] and ("buck" in c.id or "lm2596" in c.id or "regulator" in c.name.lower()):
                subsystems["power"]["components"].append(node)
                regulator_comp = c
            elif cat in ["microcontroller", "processor"]:
                subsystems["control"]["components"].append(node)
                if cat == "processor" and not sbc_comp:
                    sbc_comp = c
                if not mcu_comp:
                    mcu_comp = c
            elif cat in ["sensors", "camera"]:
                subsystems["sensors"]["components"].append(node)
                sensors_list.append(c)
            elif cat == "motor_driver":
                subsystems["driver"]["components"].append(node)
                if not driver_comp:
                    driver_comp = c
            elif cat == "motors":
                subsystems["actuators"]["components"].append(node)
                motors_list.append(c)
            elif cat == "communication":
                subsystems["communication"]["components"].append(node)
                comm_list.append(c)
            elif cat == "chassis":
                subsystems["chassis"]["components"].append(node)
                chassis_comp = c
            else:
                subsystems["peripherals"]["components"].append(node)

            nodes.append(node)

        # Primary host compute node: prefer SBC (Raspberry Pi) or MCU (ESP32/Arduino)
        primary_brain = sbc_comp or mcu_comp

        # 2. Generate Directed Edges (Power Distribution, Control PWM, Sensor Buses, Telemetry)
        # --- A. Power Distribution Rails ---
        if battery_comp:
            if regulator_comp:
                edges.append({
                    "source": battery_comp.id,
                    "target": regulator_comp.id,
                    "type": "power",
                    "label": f"Raw DC Battery Voltage ({battery_comp.voltage})",
                    "color": "#EF4444"
                })
                if primary_brain:
                    edges.append({
                        "source": regulator_comp.id,
                        "target": primary_brain.id,
                        "type": "power",
                        "label": "5V / 3.3V Regulated Logic VCC",
                        "color": "#F59E0B"
                    })
                # If both SBC and MCU exist, supply regulated power to both
                if sbc_comp and mcu_comp and sbc_comp.id != mcu_comp.id:
                    edges.append({
                        "source": regulator_comp.id,
                        "target": mcu_comp.id,
                        "type": "power",
                        "label": "3.3V Logic VCC",
                        "color": "#F59E0B"
                    })
            elif primary_brain:
                # Direct battery supply
                edges.append({
                    "source": battery_comp.id,
                    "target": primary_brain.id,
                    "type": "power",
                    "label": f"Direct Logic Supply ({battery_comp.voltage})",
                    "color": "#F59E0B"
                })

            # High Current Motor Rail to Motor Driver
            if driver_comp:
                edges.append({
                    "source": battery_comp.id,
                    "target": driver_comp.id,
                    "type": "power",
                    "label": f"High Current Motor Rail ({battery_comp.voltage})",
                    "color": "#EF4444"
                })

        # --- B. Control & Actuator Signals ---
        if primary_brain and driver_comp:
            edges.append({
                "source": primary_brain.id,
                "target": driver_comp.id,
                "type": "control_pwm",
                "label": "PWM Speed & Direction (GPIO)",
                "color": "#3B82F6"
            })

        for m in motors_list:
            if driver_comp:
                edges.append({
                    "source": driver_comp.id,
                    "target": m.id,
                    "type": "power",
                    "label": "H-Bridge Motor Output (Phase / Polarity)",
                    "color": "#EC4899"
                })
            elif primary_brain:
                edges.append({
                    "source": primary_brain.id,
                    "target": m.id,
                    "type": "control_pwm",
                    "label": "Direct PWM / Stepper Control Signal",
                    "color": "#3B82F6"
                })

        # Multi-compute interconnect (e.g. Raspberry Pi + Arduino/ESP32)
        compute_nodes = [c for c in components if c.category in ["microcontroller", "processor"]]
        if len(compute_nodes) >= 2:
            edges.append({
                "source": compute_nodes[0].id,
                "target": compute_nodes[1].id,
                "type": "serial_bridge",
                "label": "UART / USB Serial Bridge",
                "color": "#8B5CF6"
            })

        # --- C. Sensor & Perception Data Interfaces ---
        if primary_brain:
            for s in sensors_list:
                # Assign appropriate physical hardware bus protocol
                if "mpu6050" in s.id or "bno055" in s.id or "oled" in s.id:
                    sig = "I2C Bus (SDA / SCL @ 400kHz)"
                    sig_type = "data_i2c"
                elif "rplidar" in s.id or "neo-6m" in s.id:
                    sig = "UART Serial (TX / RX)"
                    sig_type = "data_uart"
                elif "camera" in s.category or "cam" in s.id or "realsense" in s.id:
                    sig = "MIPI-CSI / USB-3 High-Speed Video Stream"
                    sig_type = "data_spi"
                else:
                    sig = "GPIO Trigger / Echo Signal"
                    sig_type = "gpio"

                # Route high-bandwidth sensors (LiDAR / RealSense) to SBC if available
                target_brain_id = primary_brain.id
                if sbc_comp and ("rplidar" in s.id or "realsense" in s.id or "cam" in s.id):
                    target_brain_id = sbc_comp.id

                edges.append({
                    "source": s.id,
                    "target": target_brain_id,
                    "type": sig_type,
                    "label": sig,
                    "color": "#10B981"
                })

        # --- D. Telemetry & Wireless Communication ---
        if primary_brain:
            for comm in comm_list:
                if "lora" in comm.id or "sx1278" in comm.id:
                    sig = "SPI Transceiver Link (MOSI/MISO/SCK)"
                elif "hc-05" in comm.id:
                    sig = "UART Serial (TX/RX @ 9600 baud)"
                else:
                    sig = "UART / Wi-Fi AT Bus"

                edges.append({
                    "source": primary_brain.id,
                    "target": comm.id,
                    "type": "telemetry",
                    "label": sig,
                    "color": "#8B5CF6"
                })

        # --- E. Mechanical Chassis Structural Mounting ---
        if chassis_comp:
            for m in motors_list[:2]:
                edges.append({
                    "source": chassis_comp.id,
                    "target": m.id,
                    "type": "mechanical",
                    "label": "Mechanical Drive Mount",
                    "color": "#94A3B8"
                })

        # 3. Detect Missing Essential Subsystems
        missing_subsystems = []
        if not battery_comp:
            missing_subsystems.append({
                "subsystem_id": "power",
                "name": "Battery & Power Supply",
                "severity": "ERROR",
                "message": "Power subsystem missing: No battery power source detected. Robot hardware is completely unpowered."
            })
        if not primary_brain:
            missing_subsystems.append({
                "subsystem_id": "control",
                "name": "Brain & Main Controller",
                "severity": "ERROR",
                "message": "Control subsystem missing: No microcontroller or CPU present to execute control algorithms or process sensors."
            })
        if not motors_list:
            missing_subsystems.append({
                "subsystem_id": "actuators",
                "name": "Motors & Actuators",
                "severity": "ERROR",
                "message": "Actuator subsystem missing: No drive motors or actuators present for robot locomotion."
            })
        elif not driver_comp:
            missing_subsystems.append({
                "subsystem_id": "driver",
                "name": "Motor Driver & Power Stage",
                "severity": "WARNING",
                "message": "Driver stage missing: Logic controller connected directly to motors without H-Bridge power buffer."
            })
        if not sensors_list:
            missing_subsystems.append({
                "subsystem_id": "sensors",
                "name": "Sensors & Perception",
                "severity": "WARNING",
                "message": "Perception subsystem missing: No sensors found. Robot navigation operates open-loop (blind)."
            })
        if not chassis_comp:
            missing_subsystems.append({
                "subsystem_id": "chassis",
                "name": "Mechanical Structure & Chassis",
                "severity": "WARNING",
                "message": "Chassis missing: No physical frame structure to mount actuators, battery, and compute modules."
            })

        # 4. Detect Disconnected Components
        connected_node_ids = set()
        for e in edges:
            connected_node_ids.add(e["source"])
            connected_node_ids.add(e["target"])

        disconnected_components = [
            c.name for c in components if c.id not in connected_node_ids
        ]

        # 5. Detect Incompatible Connections
        incompatible_connections = []
        if battery_comp and primary_brain:
            is_high_batt = any(v in battery_comp.voltage for v in ["11.1V", "14.8V", "24V", "36V"])
            needs_low_vcc = any(v in primary_brain.voltage for v in ["3.3V", "5V", "USB-C"])
            if is_high_batt and needs_low_vcc and not regulator_comp:
                incompatible_connections.append({
                    "source": battery_comp.id,
                    "target": primary_brain.id,
                    "type": "voltage_blowout_hazard",
                    "severity": "ERROR",
                    "message": f"Hazardous Overvoltage: {battery_comp.name} ({battery_comp.voltage}) connected directly to {primary_brain.name} without DC-DC Buck Step-Down Regulator."
                })

        for s in sensors_list:
            if s.id in ["rplidar-a1", "realsense-d435"] and not sbc_comp:
                incompatible_connections.append({
                    "source": s.id,
                    "target": primary_brain.id,
                    "type": "compute_bottleneck",
                    "severity": "WARNING",
                    "message": f"Bandwidth Bottleneck: High-speed sensor '{s.name}' connected to basic microcontroller '{primary_brain.name}' instead of SBC."
                })

        # 6. Signal Flow Category Summary
        flow_summary = {
            "power_rails": sum(1 for e in edges if e["type"] == "power"),
            "pwm_control": sum(1 for e in edges if e["type"] == "control_pwm"),
            "sensor_data": sum(1 for e in edges if e["type"] in ["data_i2c", "data_uart", "data_spi", "gpio"]),
            "telemetry_rf": sum(1 for e in edges if e["type"] in ["telemetry", "serial_bridge"]),
            "mechanical": sum(1 for e in edges if e["type"] == "mechanical")
        }

        # Active subsystems (include only those with at least one component)
        active_subsystems = {k: v for k, v in subsystems.items() if len(v["components"]) > 0}

        # Validation status for diagram
        critical_missing = any(m["severity"] == "ERROR" for m in missing_subsystems)
        has_warnings = any(m["severity"] == "WARNING" for m in missing_subsystems) or len(incompatible_connections) > 0
        val_status = "FAILED" if critical_missing else ("WARNING" if has_warnings else "PASSED")

        summary_text = (
            f"Dynamic architecture block diagram generated for {len(nodes)} components across "
            f"{len(active_subsystems)} functional subsystems with {len(edges)} routed signals "
            f"({flow_summary['power_rails']} power rails, {flow_summary['pwm_control']} control PWM lines, "
            f"{flow_summary['sensor_data']} perception buses, {flow_summary['telemetry_rf']} telemetry links)."
        )

        return {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "subsystems": active_subsystems,
            "all_subsystems_template": subsystems,
            "nodes": nodes,
            "edges": edges,
            "missing_subsystems": missing_subsystems,
            "disconnected_components": disconnected_components,
            "incompatible_connections": incompatible_connections,
            "flow_summary": flow_summary,
            "validation_status": val_status,
            "architecture_summary": summary_text
        }

block_diagram_generator = RobotBlockDiagramGenerator()
