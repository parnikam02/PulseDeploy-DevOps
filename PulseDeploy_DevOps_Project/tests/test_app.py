import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["DATA_FILE"] = str(Path(__file__).resolve().parents[1] / "test_state.json")
import app as project

def setup_function():
    project.DATA_FILE = Path(os.environ["DATA_FILE"])
    if project.DATA_FILE.exists():
        project.DATA_FILE.unlink()
    project.save_state(json.loads(json.dumps(project.DEFAULT_STATE)))

def teardown_function():
    if project.DATA_FILE.exists():
        project.DATA_FILE.unlink()

def test_dashboard_loads():
    response = project.app.test_client().get("/")
    assert response.status_code == 200
    assert b"PulseDeploy" in response.data

def test_health_endpoint_is_healthy_initially():
    response = project.app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"

def test_deployment_creates_new_version():
    response = project.app.test_client().post("/api/deploy", json={"strategy":"blue-green","note":"test release"})
    assert response.status_code == 201
    assert response.get_json()["state"]["service"]["version"] == "v1.2.0"

def test_failure_and_self_healing():
    client = project.app.test_client()
    client.post("/api/failure")
    assert client.get("/health").status_code == 503
    response = client.post("/api/health-check")
    assert response.status_code == 200
    assert response.get_json()["state"]["service"]["status"] == "healthy"
    assert response.get_json()["state"]["service"]["recoveries"] == 1

def test_auto_heal_can_be_disabled():
    client = project.app.test_client()
    client.post("/api/auto-heal", json={"enabled":False})
    client.post("/api/failure")
    response = client.post("/api/health-check")
    assert response.status_code == 503
