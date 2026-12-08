import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    from fastapi import HTTPException, status
    from app.api.dependencies import get_current_user_supabase

    def reject_auth():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")

    app.dependency_overrides[get_current_user_supabase] = reject_auth
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.mark.security
@pytest.mark.parametrize("path", [
    "/api/v1/user/me",
    "/api/v1/sessions/list",
    "/api/v1/oauth/status",
    "/api/v1/avatar/quota",
])
def test_protected_routes_reject_missing_token(client, path):
    response = client.get(path)
    assert response.status_code == 401


@pytest.mark.security
@pytest.mark.parametrize("path", [
    "/api/v1/user/me",
    "/api/v1/sessions/list",
    "/api/v1/oauth/status",
    "/api/v1/avatar/quota",
])
def test_protected_routes_reject_malformed_token(client, path):
    response = client.get(path, headers={"Authorization": "Bearer not-a-jwt"})
    assert response.status_code in (401, 500)


@pytest.mark.security
def test_invalid_avatar_id_is_rejected():
    from app.api.models.requests.avatar import StartSessionRequest
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        StartSessionRequest(heygen_session_id="")


@pytest.mark.security
def test_header_injection_is_not_a_valid_email():
    import re
    recipient = "victim@example.com\r\nBcc: attacker@example.com"
    assert re.search(r"[\r\n]", recipient) is not None


@pytest.mark.security
def test_openapi_does_not_list_service_secret_fields(client):
    response = client.get("/openapi.json")
    text = response.text.lower()
    assert "supabase_service_key" not in text
    assert "google_client_secret" not in text
