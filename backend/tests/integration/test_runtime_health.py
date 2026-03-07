from fastapi.testclient import TestClient

from backend.app.api.dependencies import reset_engine_cache
from backend.app.core.config import reset_settings_cache


def test_health_and_readiness(monkeypatch):
    monkeypatch.setenv("APP_NAME", "lette-test")
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")

    reset_settings_cache()
    reset_engine_cache()

    from backend.app.main import app

    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "service": "lette-test"}

    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json() == {"status": "ready", "database": "ok"}
