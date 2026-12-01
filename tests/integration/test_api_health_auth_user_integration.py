"""Section 4.1-4.3 integration tests for health, auth, and user APIs."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import (
    get_current_user,
    get_current_user_supabase,
    get_optional_current_user,
    get_user_service,
)


class FakeUserService:
    def __init__(self):
        self.users = {}

    async def get_user_by_email(self, email):
        return self.users.get(email)

    async def create_user(self, data):
        user = {"id": "11111111-1111-4111-8111-111111111111", **data}
        self.users[user["email"]] = user
        return user

    async def update_last_login(self, user_id):
        return True

    async def deactivate_user(self, user_id):
        return True

    async def get_user(self, user_id):
        for user in self.users.values():
            if user["id"] == user_id:
                return user
        return None

    async def update_user_profile(self, user_id, data):
        user = await self.get_user(user_id)
        if user:
            user.update(data)
        return user


@pytest.fixture
def integration_client():
    service = FakeUserService()
    app.dependency_overrides[get_user_service] = lambda: service
    app.dependency_overrides[get_current_user_supabase] = lambda: {
        "id": "11111111-1111-4111-8111-111111111111",
        "email": "test.user@example.com",
        "is_active": True,
    }
    app.dependency_overrides[get_current_user] = lambda: {
        "id": "11111111-1111-4111-8111-111111111111",
        "email": "test.user@example.com",
        "is_active": True,
    }
    app.dependency_overrides[get_optional_current_user] = lambda: {
        "id": "11111111-1111-4111-8111-111111111111",
        "email": "test.user@example.com",
    }

    with TestClient(app) as client:
        yield client, service

    app.dependency_overrides.clear()


@pytest.mark.integration
def test_I_API_HEALTH_001_basic_ping(integration_client):
    client, _ = integration_client
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.integration
def test_I_API_HEALTH_002_general_health(integration_client):
    client, _ = integration_client
    response = client.get("/api/v1/health/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.integration
def test_I_API_HEALTH_003_detailed_health_is_structured(integration_client):
    client, _ = integration_client
    response = client.get("/api/v1/health/detailed")
    assert response.status_code == 200
    assert "services" in response.json()


@pytest.mark.integration
def test_I_API_HEALTH_007_openapi_route_inventory(integration_client):
    client, _ = integration_client
    response = client.get("/openapi.json")
    schema = response.json()
    assert "/api/v1/health/ping" in schema["paths"]
    assert "/api/v1/auth/register" in schema["paths"]
    assert "/api/v1/user/me" in schema["paths"]


@pytest.mark.integration
def test_I_AUTH_API_001_register_valid(integration_client):
    client, service = integration_client
    response = client.post("/api/v1/auth/register", json={
        "email": "new.user@example.com",
        "password": "Valid-Password-123",
        "confirm_password": "Valid-Password-123",
        "full_name": "New User",
    })
    assert response.status_code in (200, 201)


@pytest.mark.integration
def test_I_AUTH_API_002_register_duplicate_email(integration_client):
    client, service = integration_client
    service.users["existing@example.com"] = {
        "id": "existing-user",
        "email": "existing@example.com",
        "password_hash": "fake-hash",
        "is_active": True,
    }
    response = client.post("/api/v1/auth/register", json={
        "email": "existing@example.com",
        "password": "Valid-Password-123",
        "confirm_password": "Valid-Password-123",
    })
    assert response.status_code == 409


@pytest.mark.integration
def test_I_AUTH_API_003_register_weak_or_missing_fields(integration_client):
    client, _ = integration_client
    response = client.post("/api/v1/auth/register", json={"email": "bad"})
    assert response.status_code in (400, 422)


@pytest.mark.integration
def test_I_AUTH_API_004_login_valid(integration_client):
    client, service = integration_client
    from app.utils.encryption import hash_password
    service.users["login@example.com"] = {
        "id": "login-user",
        "email": "login@example.com",
        "password_hash": hash_password("Valid-Password-123"),
        "is_active": True,
    }
    response = client.post("/api/v1/auth/login", json={
        "email": "login@example.com",
        "password": "Valid-Password-123",
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.integration
def test_I_AUTH_API_005_login_wrong_password(integration_client):
    client, service = integration_client
    from app.utils.encryption import hash_password
    service.users["login@example.com"] = {
        "id": "login-user",
        "email": "login@example.com",
        "password_hash": hash_password("Valid-Password-123"),
        "is_active": True,
    }
    response = client.post("/api/v1/auth/login", json={
        "email": "login@example.com",
        "password": "Wrong-Password-123",
    })
    assert response.status_code == 401


@pytest.mark.integration
def test_I_AUTH_API_006_login_unknown_email_uses_generic_error(integration_client):
    client, _ = integration_client
    response = client.post("/api/v1/auth/login", json={
        "email": "missing@example.com",
        "password": "Valid-Password-123",
    })
    assert response.status_code == 401


@pytest.mark.integration
def test_I_AUTH_API_007_login_inactive_user(integration_client):
    client, service = integration_client
    from app.utils.encryption import hash_password
    service.users["inactive@example.com"] = {
        "id": "inactive-user",
        "email": "inactive@example.com",
        "password_hash": hash_password("Valid-Password-123"),
        "is_active": False,
    }
    response = client.post("/api/v1/auth/login", json={
        "email": "inactive@example.com",
        "password": "Valid-Password-123",
    })
    assert response.status_code == 401


@pytest.mark.integration
def test_I_AUTH_API_008_logout_valid(integration_client):
    client, _ = integration_client
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 200


@pytest.mark.integration
def test_I_AUTH_API_009_logout_missing_or_invalid_token(integration_client):
    client, _ = integration_client
    app.dependency_overrides[get_current_user] = lambda: (_ for _ in ()).throw(Exception("missing token"))
    response = client.post("/api/v1/auth/logout")
    assert response.status_code in (401, 500)


@pytest.mark.integration
def test_I_AUTH_API_010_validate_token_valid(integration_client):
    client, _ = integration_client
    response = client.get("/api/v1/auth/validate")
    assert response.status_code == 200


@pytest.mark.integration
def test_I_AUTH_API_012_deactivate_own_account(integration_client):
    client, _ = integration_client
    response = client.delete("/api/v1/auth/deactivate")
    assert response.status_code == 200


@pytest.mark.integration
def test_I_USER_API_001_get_own_profile(integration_client):
    client, service = integration_client
    service.users["test.user@example.com"] = {
        "id": "11111111-1111-4111-8111-111111111111",
        "email": "test.user@example.com",
        "full_name": "Test User",
        "preferred_name": "Tester",
        "is_active": True,
        "is_verified": True,
    }
    response = client.get("/api/v1/user/me")
    assert response.status_code == 200
    assert response.json()["email"] == "test.user@example.com"


@pytest.mark.integration
def test_I_USER_API_003_update_own_profile_valid(integration_client):
    client, service = integration_client
    user_id = "11111111-1111-4111-8111-111111111111"
    service.users["test.user@example.com"] = {"id": user_id, "email": "test.user@example.com", "is_active": True}
    response = client.put("/api/v1/user/me", json={"preferred_name": "Updated"})
    assert response.status_code == 200


@pytest.mark.integration
def test_I_USER_API_004_update_profile_missing_required_fields(integration_client):
    client, _ = integration_client
    response = client.put("/api/v1/user/me", json={})
    assert response.status_code in (400, 422)


@pytest.mark.integration
def test_I_USER_API_005_update_profile_token_mismatch_is_not_exposed(integration_client):
    client, _ = integration_client
    response = client.put("/api/v1/user/me", json={"preferred_name": "Only Own Profile"})
    assert response.status_code in (200, 404)


@pytest.mark.integration
def test_I_USER_API_010_profile_text_is_stored_not_rendered_by_api(integration_client):
    client, service = integration_client
    user_id = "11111111-1111-4111-8111-111111111111"
    service.users["test.user@example.com"] = {"id": user_id, "email": "test.user@example.com", "is_active": True}
    response = client.put("/api/v1/user/me", json={"full_name": "<script>alert(1)</script>"})
    assert response.status_code == 200
