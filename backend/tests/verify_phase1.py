import sys
import os

# Ensure backend directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient

def run_phase1_verification():
    print("=== ExamRAG Phase 1 Verification ===")
    
    # 1. Config Test
    from app.config import settings
    assert settings.PROJECT_NAME == "ExamRAG", "Project name mismatch"
    assert settings.API_V1_STR == "/api", "API prefix mismatch"
    print("[PASS] Configuration settings loaded successfully.")
    print(f"       - App: {settings.PROJECT_NAME}")
    print(f"       - Vector Store Host: {settings.QDRANT_HOST}:{settings.QDRANT_PORT}")
    print(f"       - DB URL: {settings.DATABASE_URL}")
    
    # 2. FastAPI Health Endpoint Test
    from app.main import app
    client = TestClient(app)
    response = client.get("/api/health")
    assert response.status_code == 200, f"Health check failed with status {response.status_code}"
    health_data = response.json()
    assert health_data["status"] == "healthy", "Health status not healthy"
    print("[PASS] GET /api/health returned 200 OK:")
    print(f"       {health_data}")

    # 3. Root Endpoint Test
    root_res = client.get("/")
    assert root_res.status_code == 200, "Root endpoint failed"
    print("[PASS] GET / returned 200 OK:")
    print(f"       {root_res.json()}")

    print("\nPhase 1 backend verification completed cleanly with 0 errors!")

if __name__ == "__main__":
    run_phase1_verification()
