from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_api_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "online"

def test_api_list_components():
    res = client.get("/api/components")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) > 10

def test_api_list_environments():
    res = client.get("/api/environments")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) >= 8

def test_api_recommend():
    payload = {
        "budget": 20000,
        "purpose": "Warehouse Patrol",
        "environment_id": "warehouse",
        "required_tasks": ["obstacle_avoidance"],
        "mobility_type": "wheeled",
        "payload_kg": 2.0,
        "required_sensors": ["ultrasonic", "lidar"],
        "operating_conditions": "normal"
    }
    res = client.post("/api/recommend", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["total_cost"] <= 20000
    assert len(data["selected_components"]) > 0

def test_api_custom_environment():
    payload = {
        "prompt_text": "Create an environment representing a warehouse with narrow aisles, 20 obstacles and low lighting."
    }
    res = client.post("/api/environment/custom", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["obstacle_count"] == 20
    assert data["obstacle_density"] == "high"

def test_api_explain_component():
    payload = {
        "component_id": "hcsr04",
        "robot_purpose": "Obstacle Avoider",
        "environment_name": "Indoor Room"
    }
    res = client.post("/api/explain-component", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "what_it_does" in data
    assert "why_selected_for_this_robot" in data
