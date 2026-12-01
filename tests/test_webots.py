import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.webots.manager import webots_manager

client = TestClient(app)

def test_webots_status():
    response = client.get("/api/webots/status")
    assert response.status_code == 200
    data = response.json()
    assert "installed" in data
    assert "active_mode" in data
    assert "project_files_ready" in data
    assert data["project_files_ready"]["world_file"] is True
    assert data["project_files_ready"]["proto_file"] is True
    assert data["project_files_ready"]["controller_file"] is True

def test_generate_webots_world():
    payload = {
        "environment_id": "warehouse",
        "components": [
            {"id": "esp32-s3", "category": "microcontroller", "weight_g": 20},
            {"id": "rplidar-a1", "category": "sensor", "weight_g": 170, "name": "RPLIDAR A1"},
        ]
    }
    response = client.post("/api/webots/generate-world", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "VRML_SIM" in data["world_definition"]
    assert "BudgetRobot" in data["world_definition"]

def test_webots_download_project():
    response = client.get("/api/webots/download-project")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    assert len(response.content) > 100
