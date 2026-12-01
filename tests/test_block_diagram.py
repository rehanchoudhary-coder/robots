import pytest
from backend.database.repository import repository
from backend.models.schemas import ComponentItem
from backend.analytics.diagram import block_diagram_generator
from backend.api.routes import generate_block_diagram

def test_valid_robot_configuration_diagram():
    """Verify diagram generation for a complete, valid robot configuration."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    
    valid_stack = [
        comp_map["arduino-uno-r3"],
        comp_map["dc-gearmotor-12v"],
        comp_map["l298n"],
        comp_map["lipo-3s"],
        comp_map["acrylic-2wd"],
        comp_map["hcsr04"],
        comp_map["hc-05"],
        comp_map["lm2596"]
    ]
    
    diagram = block_diagram_generator.generate_diagram(valid_stack)
    
    # Structural assertions
    assert "nodes" in diagram
    assert "edges" in diagram
    assert "subsystems" in diagram
    assert diagram["total_nodes"] == len(valid_stack)
    assert diagram["total_edges"] > 0
    assert diagram["validation_status"] in ["PASSED", "WARNING"]
    
    # Subsystems verification
    subsystems = diagram["subsystems"]
    assert "power" in subsystems
    assert "control" in subsystems
    assert "driver" in subsystems
    assert "actuators" in subsystems
    assert "sensors" in subsystems
    assert "communication" in subsystems
    assert "chassis" in subsystems
    
    # Signal flow category checks
    flows = diagram["flow_summary"]
    assert flows["power_rails"] > 0
    assert flows["pwm_control"] > 0
    assert flows["sensor_data"] > 0
    assert flows["telemetry_rf"] > 0

def test_different_configurations_produce_different_diagrams():
    """Verify that distinct robot configurations dynamically generate different diagrams."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    
    # Config A: Basic Arduino 2WD Rover
    config_a = [
        comp_map["arduino-uno-r3"],
        comp_map["dc-gearmotor-12v"],
        comp_map["l298n"],
        comp_map["liion-18650-pack"],
        comp_map["acrylic-2wd"],
        comp_map["hcsr04"]
    ]
    
    # Config B: High-end Raspberry Pi 5 + BLDC + LiDAR + RealSense + Tracked Chassis
    config_b = [
        comp_map["raspberry-pi-5"],
        comp_map["bldc-motor-350w"],
        comp_map["cytron-13a"],
        comp_map["lipo-4s"],
        comp_map["tracked-chassis"],
        comp_map["rplidar-a1"],
        comp_map["realsense-d435"],
        comp_map["sx1278-lora"],
        comp_map["lm2596"]
    ]
    
    diag_a = block_diagram_generator.generate_diagram(config_a)
    diag_b = block_diagram_generator.generate_diagram(config_b)
    
    # Distinct node counts
    assert diag_a["total_nodes"] != diag_b["total_nodes"]
    
    # Distinct edge counts
    assert diag_a["total_edges"] != diag_b["total_edges"]
    
    # Distinct nodes
    nodes_a = {n["id"] for n in diag_a["nodes"]}
    nodes_b = {n["id"] for n in diag_b["nodes"]}
    assert nodes_a != nodes_b
    assert "arduino-uno-r3" in nodes_a
    assert "raspberry-pi-5" in nodes_b
    assert "rplidar-a1" in nodes_b
    
    # Distinct edge labels and bus protocols
    labels_a = {e["label"] for e in diag_a["edges"]}
    labels_b = {e["label"] for e in diag_b["edges"]}
    assert any("UART Serial" in l for l in labels_b)  # RPLIDAR uses UART
    assert any("LoRa" in l or "SPI Transceiver" in l for l in labels_b)

def test_missing_subsystems_detection():
    """Verify that omitting essential subsystems is correctly identified and flagged."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    
    # Unpowered & Brainless configuration: only a motor and a chassis
    defective_stack = [
        comp_map["dc-gearmotor-12v"],
        comp_map["acrylic-2wd"]
    ]
    
    diag = block_diagram_generator.generate_diagram(defective_stack)
    
    # Must flag missing subsystems
    assert len(diag["missing_subsystems"]) > 0
    missing_ids = {m["subsystem_id"] for m in diag["missing_subsystems"]}
    
    assert "power" in missing_ids      # Battery missing
    assert "control" in missing_ids    # Controller missing
    assert diag["validation_status"] == "FAILED"
    
    # Check severity
    critical_missing = [m for m in diag["missing_subsystems"] if m["severity"] == "ERROR"]
    assert len(critical_missing) >= 2

def test_incompatible_connection_detection():
    """Verify that dangerous wiring (e.g. 11.1V battery directly to 3.3V MCU without regulator) is detected."""
    all_comps = repository.get_all_components()
    comp_map = {c.id: c for c in all_comps}
    
    # LiPo 3S (11.1V) connected to ESP32-S3 (3.3V) WITHOUT buck converter
    hazard_stack = [
        comp_map["esp32-s3"],
        comp_map["dc-gearmotor-12v"],
        comp_map["l298n"],
        comp_map["lipo-3s"],
        comp_map["acrylic-2wd"]
    ]
    
    diag = block_diagram_generator.generate_diagram(hazard_stack)
    assert len(diag["incompatible_connections"]) > 0
    hazard = diag["incompatible_connections"][0]
    assert hazard["source"] == "lipo-3s"
    assert hazard["target"] == "esp32-s3"
    assert hazard["severity"] == "ERROR"
    assert "Overvoltage" in hazard["message"] or "blowout" in hazard["message"].lower()

def test_api_generate_block_diagram_route():
    """Verify the /api/analytics/diagram endpoint handler."""
    all_comps = repository.get_all_components()
    subset = [c.model_dump() for c in all_comps[:6]]
    
    res = generate_block_diagram({"components": subset})
    assert "total_nodes" in res
    assert "total_edges" in res
    assert "subsystems" in res
    assert "flow_summary" in res
    assert "validation_status" in res
    assert res["total_nodes"] == 6
