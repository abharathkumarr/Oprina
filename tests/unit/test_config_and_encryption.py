import base64
import pytest
from cryptography.fernet import Fernet

from app.config import Settings
from app.utils.encryption import EncryptionManager, hash_password, verify_password, generate_secure_token


@pytest.mark.unit
def test_settings_cors_origins_are_normalized():
    settings = Settings(CORS_ORIGINS=" http://localhost:5173, http://localhost:3000 ")
    assert settings.CORS_ORIGINS_LIST == ["http://localhost:5173", "http://localhost:3000"]


@pytest.mark.unit
@pytest.mark.parametrize("client_id,client_secret,expected", [("id", "secret", True), ("", "secret", False), ("id", "", False), ("", "", False)])
def test_oauth_configured_requires_both_credentials(client_id, client_secret, expected):
    settings = Settings(GOOGLE_CLIENT_ID=client_id, GOOGLE_CLIENT_SECRET=client_secret)
    assert settings.oauth_configured is expected


@pytest.mark.unit
def test_frontend_urls_are_derived_consistently():
    settings = Settings(FRONTEND_URL="https://example.com")
    assert settings.FRONTEND_SETTINGS_URL == "https://example.com/settings/connected-apps"
    assert settings.FRONTEND_DASHBOARD_URL == "https://example.com/dashboard"
    assert settings.FRONTEND_LOGIN_URL == "https://example.com/login"


@pytest.mark.unit
def test_encryption_round_trip():
    key = Fernet.generate_key()
    manager = EncryptionManager(base64.b64encode(key).decode())
    ciphertext = manager.encrypt("access-token-秘密")
    assert ciphertext != "access-token-秘密"
    assert manager.decrypt(ciphertext) == "access-token-秘密"


@pytest.mark.unit
def test_encryption_missing_key_is_rejected(monkeypatch):
    import app.utils.encryption as module
    monkeypatch.setattr(module, "get_settings", lambda: type("S", (), {"ENCRYPTION_KEY": ""})())
    with pytest.raises(ValueError, match="ENCRYPTION_KEY"):
        EncryptionManager()


@pytest.mark.unit
def test_encryption_tampering_is_rejected():
    key = Fernet.generate_key()
    manager = EncryptionManager(base64.b64encode(key).decode())
    ciphertext = manager.encrypt("safe")
    tampered = ciphertext[:-1] + ("A" if ciphertext[-1] != "A" else "B")
    with pytest.raises(Exception):
        manager.decrypt(tampered)


@pytest.mark.unit
def test_password_hash_and_verification():
    password = "Correct-Horse-Battery-Staple-2026"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong-password", hashed)


@pytest.mark.unit
def test_password_too_short_is_rejected():
    from app.utils.errors import ValidationError
    with pytest.raises(ValidationError):
        hash_password("short")


@pytest.mark.unit
def test_generate_secure_token_length():
    token = generate_secure_token(24)
    assert isinstance(token, str)
    assert len(token) > 0
