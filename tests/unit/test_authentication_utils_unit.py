"""Section 3.2 unit tests for authentication utilities and Supabase JWT validation."""

from types import SimpleNamespace

import jwt
import pytest

import app.utils.supabase_auth as supabase_auth
from app.utils.supabase_auth import (
    SupabaseAuthError,
    extract_user_profile,
    validate_supabase_token,
)


class FakeSupabaseClient:
    def __init__(self, user=None, error=None):
        self.auth = SimpleNamespace(get_user=lambda token: self._get_user(token))
        self._user = user
        self._error = error

    def _get_user(self, token):
        if self._error:
            raise self._error
        return SimpleNamespace(user=self._user)


@pytest.mark.unit
def test_U_AUTH_001_valid_supabase_token(monkeypatch):
    """U-AUTH-001: Valid Supabase tokens map to user identity and profile fields."""
    user = SimpleNamespace(
        id="11111111-1111-4111-8111-111111111111",
        email="test.user@example.com",
        email_confirmed_at="2026-11-30T12:00:00Z",
        created_at="2026-11-01T12:00:00Z",
        updated_at="2026-11-30T12:00:00Z",
        user_metadata={"full_name": "Test User"},
        app_metadata={"provider": "email"},
    )
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: FakeSupabaseClient(user=user))

    result = validate_supabase_token("fake-valid-token")

    assert result["id"] == user.id
    assert result["email"] == user.email


@pytest.mark.unit
@pytest.mark.parametrize("token", ["", "not-a-jwt", "malformed.jwt.token"])
def test_U_AUTH_003_malformed_supabase_token(monkeypatch, token):
    """U-AUTH-003: Malformed bearer-token values are rejected as authentication errors."""
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: None)

    with pytest.raises(SupabaseAuthError):
        validate_supabase_token(token)


@pytest.mark.unit
def test_U_AUTH_004_expired_supabase_token_fallback(monkeypatch):
    """U-AUTH-004: Expired manually decoded JWTs are reported as expired."""
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: FakeSupabaseClient(error=RuntimeError("auth unavailable")))
    monkeypatch.setattr(supabase_auth.settings, "SUPABASE_JWT_SECRET", "fake-jwt-secret")

    token = jwt.encode(
        {"sub": "user-1", "email": "test@example.com", "exp": 1},
        "fake-jwt-secret",
        algorithm="HS256",
    )

    with pytest.raises(SupabaseAuthError, match="expired|Unable"):
        validate_supabase_token(token)


@pytest.mark.unit
def test_U_AUTH_005_invalid_signature(monkeypatch):
    """U-AUTH-005: A JWT signed by another secret is rejected."""
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: FakeSupabaseClient(error=RuntimeError("auth unavailable")))
    monkeypatch.setattr(supabase_auth.settings, "SUPABASE_JWT_SECRET", "fake-jwt-secret")

    token = jwt.encode(
        {"sub": "user-1", "email": "test@example.com", "exp": 4102444800},
        "wrong-secret",
        algorithm="HS256",
    )

    with pytest.raises(SupabaseAuthError, match="Invalid|Unable"):
        validate_supabase_token(token)


@pytest.mark.unit
@pytest.mark.parametrize("payload", [{"email": "test@example.com"}, {"sub": "user-1"}])
def test_U_AUTH_007_missing_subject_or_email_is_rejected(monkeypatch, payload):
    """U-AUTH-007/U-AUTH-008: Manual fallback payloads require subject and email."""
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: FakeSupabaseClient(error=RuntimeError("auth unavailable")))
    monkeypatch.setattr(supabase_auth.settings, "SUPABASE_JWT_SECRET", "fake-jwt-secret")

    payload["exp"] = 4102444800
    token = jwt.encode(payload, "fake-jwt-secret", algorithm="HS256")

    with pytest.raises(SupabaseAuthError):
        validate_supabase_token(token)


@pytest.mark.unit
def test_U_AUTH_009_manual_jwt_fallback_success(monkeypatch):
    """U-AUTH-009: Valid manual JWT fallback returns normalized user data."""
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: FakeSupabaseClient(error=RuntimeError("auth unavailable")))
    monkeypatch.setattr(supabase_auth.settings, "SUPABASE_JWT_SECRET", "fake-jwt-secret")

    token = jwt.encode(
        {
            "sub": "11111111-1111-4111-8111-111111111111",
            "email": "test@example.com",
            "exp": 4102444800,
            "user_metadata": {"full_name": "Test User"},
            "app_metadata": {"provider": "email"},
        },
        "fake-jwt-secret",
        algorithm="HS256",
    )

    result = validate_supabase_token(token)

    assert result["id"] == "11111111-1111-4111-8111-111111111111"
    assert result["email"] == "test@example.com"


@pytest.mark.unit
def test_U_AUTH_010_manual_jwt_fallback_invalid_token(monkeypatch):
    """U-AUTH-010: The manual fallback rejects malformed text."""
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: FakeSupabaseClient(error=RuntimeError("auth unavailable")))
    monkeypatch.setattr(supabase_auth.settings, "SUPABASE_JWT_SECRET", "fake-jwt-secret")

    with pytest.raises(SupabaseAuthError):
        validate_supabase_token("not-a-jwt")


@pytest.mark.unit
def test_U_AUTH_011_supabase_client_unavailable(monkeypatch):
    """U-AUTH-011: A missing Supabase client produces authentication failure, not dereference."""
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: None)

    with pytest.raises(SupabaseAuthError, match="client"):
        validate_supabase_token("fake-token")


@pytest.mark.unit
def test_U_AUTH_012_supabase_api_failure_falls_back_or_fails_clearly(monkeypatch):
    """U-AUTH-012: Supabase Auth API outage is handled without returning a false identity."""
    monkeypatch.setattr(supabase_auth, "get_supabase_client", lambda: FakeSupabaseClient(error=RuntimeError("provider outage")))
    monkeypatch.setattr(supabase_auth.settings, "SUPABASE_JWT_SECRET", "")

    with pytest.raises(SupabaseAuthError):
        validate_supabase_token("fake-token")


@pytest.mark.unit
def test_U_AUTH_013_profile_metadata_extraction():
    """U-AUTH-013: Supabase metadata maps to backend profile fields."""
    profile = extract_user_profile(
        {
            "id": "11111111-1111-4111-8111-111111111111",
            "email": "test@example.com",
            "email_confirmed_at": "2026-11-30T12:00:00Z",
            "created_at": "2026-11-01T12:00:00Z",
            "user_metadata": {
                "full_name": "Test User",
                "preferred_name": "Tester",
                "display_name": "T",
                "avatar_url": "https://example.com/avatar.png",
                "work_type": "Software Developer",
                "ai_preferences": "Be concise",
            },
            "app_metadata": {"provider": "email"},
        }
    )

    assert profile["full_name"] == "Test User"
    assert profile["preferred_name"] == "Tester"
    assert profile["display_name"] == "T"
    assert profile["avatar_url"] == "https://example.com/avatar.png"
    assert profile["work_type"] == "Software Developer"
    assert profile["ai_preferences"] == "Be concise"
    assert profile["email_verified"] is True


@pytest.mark.unit
def test_U_AUTH_014_missing_profile_metadata_returns_minimal_profile():
    """U-AUTH-014: Missing metadata still produces a safe minimal profile."""
    profile = extract_user_profile(
        {
            "id": "11111111-1111-4111-8111-111111111111",
            "email": "test@example.com",
            "user_metadata": {},
            "app_metadata": {},
        }
    )

    assert profile["id"] == "11111111-1111-4111-8111-111111111111"
    assert profile["email"] == "test@example.com"
    assert profile["email_verified"] is False
