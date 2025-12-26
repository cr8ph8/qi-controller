"""Tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient

from qi_controller.main import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["mode"] == "shadow"


def test_create_session_auto_id(client):
    """Test creating a session with auto-generated ID."""
    response = client.post("/session", json={})
    
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert data["q"] == 0.0
    assert data["message"] == "Session created successfully"


def test_create_session_custom_id(client):
    """Test creating a session with custom ID."""
    session_id = "my-custom-session"
    response = client.post("/session", json={"session_id": session_id})
    
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == session_id
    assert data["q"] == 0.0


def test_create_duplicate_session(client):
    """Test that creating duplicate session fails."""
    session_id = "duplicate-session"
    
    # Create first session
    response1 = client.post("/session", json={"session_id": session_id})
    assert response1.status_code == 200
    
    # Try to create again
    response2 = client.post("/session", json={"session_id": session_id})
    assert response2.status_code == 409
    assert "already exists" in response2.json()["detail"]


def test_run_controller(client):
    """Test running the controller."""
    # Create session first
    session_response = client.post("/session", json={})
    session_id = session_response.json()["session_id"]
    
    # Run controller
    run_response = client.post(
        "/run",
        json={
            "session_id": session_id,
            "resource_usage": [3, 4]
        }
    )
    
    assert run_response.status_code == 200
    data = run_response.json()
    
    assert data["decision"] == "ALLOW"  # Shadow mode always allows
    assert data["session_id"] == session_id
    assert "run_id" in data
    assert data["energy"] == 25  # 3^2 + 4^2
    assert data["q_value"] == -25  # ΔQ = -energy
    assert data["mode"] == "shadow"
    assert data["policy_version"] == "stub-v1"


def test_run_nonexistent_session(client):
    """Test running controller with nonexistent session."""
    response = client.post(
        "/run",
        json={
            "session_id": "nonexistent-session",
            "resource_usage": [1, 2, 3]
        }
    )
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_run_multiple_times(client):
    """Test running controller multiple times updates state."""
    # Create session
    session_response = client.post("/session", json={})
    session_id = session_response.json()["session_id"]
    
    # First run
    run1 = client.post(
        "/run",
        json={"session_id": session_id, "resource_usage": [1, 1]}
    )
    assert run1.json()["q_value"] == -2  # -(1^2 + 1^2)
    
    # Second run
    run2 = client.post(
        "/run",
        json={"session_id": session_id, "resource_usage": [2, 0]}
    )
    assert run2.json()["q_value"] == -6  # -2 + -(2^2)
    
    # Third run
    run3 = client.post(
        "/run",
        json={"session_id": session_id, "resource_usage": [1]}
    )
    assert run3.json()["q_value"] == -7  # -6 + -(1^2)


def test_run_ids_unique(client):
    """Test that each run gets a unique run_id."""
    # Create session
    session_response = client.post("/session", json={})
    session_id = session_response.json()["session_id"]
    
    # Make multiple runs
    run1 = client.post(
        "/run",
        json={"session_id": session_id, "resource_usage": [1]}
    )
    run2 = client.post(
        "/run",
        json={"session_id": session_id, "resource_usage": [1]}
    )
    
    run_id_1 = run1.json()["run_id"]
    run_id_2 = run2.json()["run_id"]
    
    assert run_id_1 != run_id_2
