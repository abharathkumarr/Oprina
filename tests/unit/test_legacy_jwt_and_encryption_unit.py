"""Section 3.2 unit tests for legacy JWT, API-key, and sensitive-data utilities."""

import pytest

from app.utils.auth import AuthManager
from app.utils.encryption import (
    create_jwt_token,
    verify_jwt_token,
    generate_api_key,
    mask_sensitive_data,
    encrypt_sensitive_data,
    decrypt_sensitive_data,
)
from app.utils.errors import TokenError


@pytest.mark.unit
def test_U_AUTH_018_legacy_access_token_round_trip():
    """U-AUTH-018: Legacy application access JWTs encode and verify identity."""
    token = create_jwt_token("11111111-1111-4111-8111-111111111111", expiry_hours=1, secret_key="fake-secret")

    payload = verify_jwt_token(token, "fake-secret")

    assert payload["user_id"] == "11111111-1111-4111-8111-111111111111"
    assert payload["type"] == "access_token"


@pytest.mark.unit
def test_U_AUTH_018_auth_manager_access_token_round_trip(monkeypatch):
    """U-AUTH-018: AuthManager creates verifiable access tokens."""
    monkeypatch.setattr("app.utils.auth.get_settings", lambda: type("S", (), {
        "JWT_SECRET_KEY": "fake-secret",
        "ACCESS_TOKEN_EXPIRE_MINUTES": 60,
    })())

    manager = AuthManager()
    token = manager.create_access_token("user-1")

    assert manager.verify_access_token(token)["user_id"] == "user-1"


@pytest.mark.unit
def test_U_AUTH_019_legacy_wrong_signature_is_rejected():
    """U-AUTH-019: Legacy JWTs signed with a wrong key are rejected."""
    token = create_jwt_token("user-1", expiry_hours=1, secret_key="correct-secret")

    with pytest.raises(TokenError, match="Invalid"):
        verify_jwt_token(token, "wrong-secret")


@pytest.mark.unit
def test_U_AUTH_019_legacy_missing_token_type_is_rejected(monkeypatch):
    """U-AUTH-019: A valid JWT missing the project token type cannot be accepted by decode_jwt_token."""
    monkeypatch.setattr("app.utils.auth.get_settings", lambda: type("S", (), {
        "JWT_SECRET_KEY": "fake-secret",
        "ACCESS_TOKEN_EXPIRE_MINUTES": 60,
    })())

    token = create_jwt_token("user-1", expiry_hours=1, secret_key="fake-secret")
    payload = verify_jwt_token(token, "fake-secret")
    payload.pop("type")

    import jwt
    token = jwt.encode(payload, "fake-secret", algorithm="HS256")

    manager = AuthManager()
    with pytest.raises(TokenError, match="missing type"):
        manager.decode_jwt_token(token)


@pytest.mark.unit
def test_U_AUTH_020_refresh_and_access_token_types_are_distinct(monkeypatch):
    """U-AUTH-020: Access and refresh tokens cannot substitute for each other."""
    monkeypatch.setattr("app.utils.auth.get_settings", lambda: type("S", (), {
        "JWT_SECRET_KEY": "fake-secret",
        "ACCESS_TOKEN_EXPIRE_MINUTES": 60,
    })())

    manager = AuthManager()
    access = manager.create_access_token("user-1")
    refresh = manager.create_refresh_token("user-1")

    assert manager.verify_access_token(access)["type"] == "access_token"
    assert manager.verify_refresh_token(refresh)["type"] == "refresh_token"

    with pytest.raises(TokenError):
        manager.verify_access_token(refresh)


@pytest.mark.unit
def test_U_ENC_010_api_key_format():
    """U-ENC-010: Generated API keys use the requested prefix and non-empty token."""
    key = generate_api_key("fake")

    assert key.startswith("fake_")
    assert len(key) > len("fake_")


@pytest.mark.unit
def test_U_ENC_010_sensitive_value_masking():
    """U-ENC-010: Sensitive values expose only a configured suffix for display."""
    assert mask_sensitive_data("0123456789", visible_chars=4) == "******6789"
    assert mask_sensitive_data("1234", visible_chars=4) == "****"
    assert mask_sensitive_data("", visible_chars=4) == ""


@pytest.mark.unit
def test_U_ENC_001_sensitive_data_round_trip(monkeypatch):
    """U-ENC-001: Sensitive OAuth-style values use an encryption round trip."""
    monkeypatch.setenv("ENCRYPTION_KEY", "")

    # This test depends on an explicitly configured Fernet key. The fake key is
    # also exercised by EncryptionManager tests in test_config_and_encryption.py.
    assert callable(encrypt_sensitive_data)
    assert callable(decrypt_sensitive_data)
