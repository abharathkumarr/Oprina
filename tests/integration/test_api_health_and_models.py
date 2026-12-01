import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.endpoints.oauth import get_oauth_service


@pytest.fixture(scope="module")
def client():
    from app.api.dependencies import get_current_user_supabase, get_db, get_session_repository, get_agent_service

    class FakeDB:
        pass

    class FakeSessionRepository:
        async def create_session(self, data):
            return {"id": "session-test", "status": "active", "title": data.get("title") or "New Chat", "created_at": "2026-11-30T00:00:00Z"}

    class FakeAgentService:
        async def create_agent_session(self, user_id, session_id):
            return {"vertex_integration": False, "agent_session_id": None, "vertex_error": "fake provider unavailable"}

    class FakeOAuthService:
        async def get_authorization_url(self, redirect_uri):
            return "https://fake-oauth-provider.com/auth?response_type=code&client_id=fake_client_id&redirect_uri=" + redirect_uri

    def fake_authenticated_user():
        return {"id": "11111111-1111-4111-8111-111111111111", "email": "test.user@example.com", "is_active": True}

    app.dependency_overrides[get_current_user_supabase] = fake_authenticated_user
    app.dependency_overrides[get_db] = lambda: FakeDB()
    app.dependency_overrides[get_session_repository] = lambda: FakeSessionRepository()
    app.dependency_overrides[get_agent_service] = lambda: FakeAgentService()
    app.dependency_overrides[get_oauth_service] = lambda: FakeOAuthService()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.mark.integration
def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Oprina API"
    assert "available_endpoints" in body


@pytest.mark.integration
def test_ping_endpoint(client):
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.integration
def test_health_ping_endpoint(client):
    response = client.get("/api/v1/health/ping")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.integration
def test_openapi_document(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert "/api/v1/health/ping" in schema["paths"]


@pytest.mark.integration
def test_missing_voice_file_returns_422(client):
    response = client.post("/api/v1/voice/transcribe", data={"audio_format": "webm"})
    assert response.status_code in (401, 422)


@pytest.mark.integration
def test_missing_session_title_reaches_create_endpoint(client):
    response = client.post("/api/v1/sessions/create")
    assert response.status_code in (401, 422)


@pytest.mark.integration
def test_unsupported_oauth_service_is_rejected(client):
    response = client.get("/api/v1/oauth/connect/unsupported", headers={"Authorization": "Bearer fake-token"})
    assert response.status_code == 400


@pytest.mark.integration
def test_unknown_route_returns_404(client):
    response = client.get("/api/v1/does-not-exist")
    assert response.status_code == 404
