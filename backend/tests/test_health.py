import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Verify GET /api/health returns 200 OK and healthy status payload."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["app"] == "ExamRAG"
    assert "vector_store" in data


def test_root_endpoint():
    """Verify GET / returns root system operational status."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["project"] == "ExamRAG"
    assert data["status"] == "online"
