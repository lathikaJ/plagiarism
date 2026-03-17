import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health_endpoint():
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "engine": "ML-Transformer-V1"}

def test_check_endpoint_success():
    """Test the plagiarism check endpoint with valid data."""
    payload = {
        "text1": "Machine learning is a field of artificial intelligence.",
        "text2": "ML is a sub-field of AI."
    }
    response = client.post("/check", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "score" in data
    assert "status" in data
    assert "ai_probability" in data
    assert "ai_status" in data

def test_check_endpoint_empty():
    """Test the plagiarism check endpoint with empty strings."""
    payload = {
        "text1": "",
        "text2": "Some text"
    }
    response = client.post("/check", json=payload)
    assert response.status_code == 400
    assert "detail" in response.json()

def test_check_endpoint_validation():
    """Test the plagiarism check endpoint with missing fields."""
    payload = {
        "text1": "Only one field"
    }
    response = client.post("/check", json=payload)
    assert response.status_code == 422  # Unprocessable Entity (missing field)
