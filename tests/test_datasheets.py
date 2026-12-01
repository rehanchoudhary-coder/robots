import pytest
from fastapi import HTTPException
from backend.database.repository import repository
from backend.models.schemas import ComponentItem
from backend.api.routes import (
    list_datasheet_references,
    get_datasheet_reference,
    get_configuration_datasheets,
    build_datasheet_record
)

def test_retrieve_all_datasheets():
    """Verify that all components in the repository have structured datasheet references."""
    datasheets = list_datasheet_references()
    assert len(datasheets) >= 30
    
    # Check common required schema fields
    for ds in datasheets:
        assert "id" in ds
        assert "name" in ds
        assert "manufacturer" in ds
        assert "part_number" in ds
        assert "datasheet_url" in ds
        assert "datasheet_verified" in ds
        assert "voltage" in ds
        assert "power_consumption_mw" in ds
        assert "key_datasheet_parameters" in ds

def test_retrieve_specific_valid_component_datasheets():
    """Verify official manufacturer technical datasheet details for standard components."""
    # 1. ESP32-S3
    esp32 = get_datasheet_reference("esp32-s3")
    assert esp32["manufacturer"] == "Espressif Systems"
    assert "ESP32-S3" in esp32["part_number"]
    assert "espressif.com" in esp32["datasheet_url"]
    assert esp32["datasheet_verified"] is True
    assert esp32["datasheet_status"] == "VERIFIED"
    assert esp32["documentation_type"] == "Official Manufacturer Datasheet (PDF)"
    assert any("Operating" in k and "Temp" in k for k in esp32["key_datasheet_parameters"])
    assert any("Supply Voltage" in k for k in esp32["key_datasheet_parameters"])

    # 2. RPLIDAR A1
    rplidar = get_datasheet_reference("rplidar-a1")
    assert "slamtec" in rplidar["manufacturer"].lower()
    assert "slamtec.com" in rplidar["datasheet_url"]
    assert rplidar["datasheet_verified"] is True
    assert rplidar["documentation_type"] in ["Official Manufacturer Datasheet (PDF)", "Official Product Documentation"]
    assert "Scan Rate" in rplidar["key_datasheet_parameters"] or "Sampling Rate" in rplidar["key_datasheet_parameters"] or "Distance Range" in rplidar["key_datasheet_parameters"]

    # 3. Raspberry Pi 5
    rpi5 = get_datasheet_reference("raspberry-pi-5")
    assert "Raspberry Pi" in rpi5["manufacturer"]
    assert "raspberrypi.com" in rpi5["datasheet_url"]
    assert rpi5["datasheet_verified"] is True
    assert any(k in rpi5["key_datasheet_parameters"] for k in ["Processor", "Power Input", "Power Draw", "Operating Temp"])

    # 4. Arduino Uno R3
    uno = get_datasheet_reference("arduino-uno-r3")
    assert "Arduino" in uno["manufacturer"]
    assert "arduino.cc" in uno["datasheet_url"]
    assert uno["datasheet_verified"] is True

def test_handle_unknown_component_id():
    """Verify that querying an unknown component ID raises HTTP 404 with a helpful message."""
    with pytest.raises(HTTPException) as excinfo:
        get_datasheet_reference("non-existent-device-xyz-999")
    
    assert excinfo.value.status_code == 404
    assert "not found" in excinfo.value.detail.lower()

def test_handle_unavailable_datasheet():
    """Verify that a component with no datasheet URL is handled gracefully with 'Datasheet not available'."""
    custom_comp = ComponentItem(
        id="custom-chassis-plate",
        name="Custom Acrylic Laser-Cut Plate",
        category="chassis",
        price=350.0,
        voltage="N/A",
        power_consumption_mw=0.0,
        performance_rating=3.0,
        specs={},
        description="Custom workshop fabricated chassis bracket",
        weight_g=150.0,
        manufacturer="Local FabLab",
        part_number="FAB-BRACKET-01",
        datasheet_url="",          # No official URL
        datasheet_verified=False,
        key_datasheet_parameters={}
    )
    
    record = build_datasheet_record(custom_comp)
    assert record["datasheet_verified"] is False
    assert record["datasheet_status"] == "UNAVAILABLE"
    assert record["documentation_type"] == "Datasheet not available"
    assert record["datasheet_url"] == ""

def test_configuration_datasheet_batch():
    """Verify retrieving datasheets for a specific selected robot configuration."""
    batch_payload = {
        "component_ids": ["esp32-s3", "dc-gearmotor-12v", "l298n", "unknown-part-123"]
    }
    
    results = get_configuration_datasheets(batch_payload)
    assert len(results) == 4
    
    esp_res = next(r for r in results if r["id"] == "esp32-s3")
    assert esp_res["datasheet_status"] == "VERIFIED"
    assert esp_res["manufacturer"] == "Espressif Systems"
    
    unknown_res = next(r for r in results if r["id"] == "unknown-part-123")
    assert unknown_res["datasheet_status"] == "NOT_FOUND"
    assert unknown_res["documentation_type"] == "Datasheet not available"

def test_genuine_official_reference_domains():
    """Verify that cataloged technical URLs point to official OEM/manufacturer domains, not fake/dummy hosts."""
    components = repository.get_all_components()
    official_domains = [
        "espressif.com", "arduino.cc", "raspberrypi.com", "slamtec.com",
        "intelrealsense.com", "ti.com", "st.com", "pololu.com", "omc-stepperonline.com",
        "dfrobot.com", "waveshare.com", "elegoo.com", "sainsmart.com",
        "monolithicpower.com", "sparkfun.com", "elecfreaks.com", "u-blox.com",
        "semtech.com", "cytron.io", "allegromicro.com", "towerpro.com.tw",
        "vishay.com", "bosch-sensortec.com", "tdk.com", "ai-thinker.com",
        "adafruit.com", "toshiba.semicon-storage.com", "gensace.de", "dalybms.com",
        "dnkpower.com", "components101.com", "datasheetspdf.com", "genxbattery.com",
        "circuitbasics.com"
    ]
    
    verified_comps = [c for c in components if c.datasheet_verified and c.datasheet_url]
    assert len(verified_comps) > 0
    
    for c in verified_comps:
        url_lower = c.datasheet_url.lower()
        matches_official = any(dom in url_lower for dom in official_domains)
        assert matches_official, f"Component '{c.id}' has unverified/unexpected URL: {c.datasheet_url}"
