"""Section 3.2 unit tests for FastAPI authentication dependencies."""

from types import SimpleNamespace

import pytest
from fastapi import HTTPException

import app.api.dependencies as dependencies


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AUTH_002_missing_bearer_token_is_rejected(monkeypatch):
    """U-AUTH-002: get_current_user requires a bearer credential."""
    credentials = SimpleNamespace(credentials="")

    user_repository = SimpleNamespace()
    auth_manager = SimpleNamespace()

    monkeypatch.setattr(dependencies, "get_auth_manager", lambda: auth_manager)

    with pytest.raises(HTTPException) as exc:
        await dependencies.get_current_user(credentials, user_repository)

    assert exc.value.status_code == 401


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AUTH_015_optional_auth_without_credentials(monkeypatch):
    """U-AUTH-015: Optional authentication returns None when no credentials exist."""
    result = await dependencies.get_current_user_supabase_optional(credentials=None)

    assert result is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AUTH_015_optional_auth_valid_token(monkeypatch):
    """U-AUTH-015: Optional authentication returns a valid backend user."""
    credentials = SimpleNamespace(credentials="fake-valid-token")
    user_repository = SimpleNamespace()

    monkeypatch.setattr(dependencies, "validate_supabase_token", lambda token: {
        "id": "11111111-1111-4111-8111-111111111111",
        "email": "test@example.com",
        "user_metadata": {},
    })
    monkeypatch.setattr(dependencies, "extract_user_profile", lambda user: {
        "id": user["id"],
        "email": user["email"],
    })

    async def get_user_by_id(user_id):
        return {"id": user_id, "email": "test@example.com", "is_active": True}

    async def update_last_login(user_id):
        return {"id": user_id}

    user_repository.get_user_by_id = get_user_by_id
    user_repository.update_last_login = update_last_login

    result = await dependencies.get_current_user_supabase_optional(credentials, user_repository)

    assert result["id"] == "11111111-1111-4111-8111-111111111111"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AUTH_017_optional_auth_invalid_token(monkeypatch):
    """U-AUTH-017: Invalid optional-auth tokens do not produce an identity."""
    credentials = SimpleNamespace(credentials="malformed-token")

    class FakeAuthError(Exception):
        pass

    def reject_token(token):
        raise dependencies.SupabaseAuthError("Invalid token")

    monkeypatch.setattr(dependencies, "validate_supabase_token", reject_token)

    result = await dependencies.get_current_user_supabase_optional(credentials, SimpleNamespace())

    assert result is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AUTH_020_inactive_backend_user_is_rejected(monkeypatch):
    """U-AUTH-020: Inactive/deactivated backend users cannot authenticate."""
    credentials = SimpleNamespace(credentials="fake-valid-token")

    monkeypatch.setattr(dependencies, "validate_supabase_token", lambda token: {
        "id": "11111111-1111-4111-8111-111111111111",
        "email": "inactive@example.com",
        "user_metadata": {},
    })
    monkeypatch.setattr(dependencies, "extract_user_profile", lambda user: {
        "id": user["id"],
        "email": user["email"],
    })

    async def get_user_by_id(user_id):
        return {"id": user_id, "email": "inactive@example.com", "is_active": False}

    user_repository = SimpleNamespace(get_user_by_id=get_user_by_id)

    with pytest.raises(HTTPException) as exc:
        await dependencies.get_current_user_supabase(credentials, user_repository)

    assert exc.value.status_code == 401
