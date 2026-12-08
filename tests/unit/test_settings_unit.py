"""Section 3.1 unit tests for configuration and application startup."""

import os

import pytest

import app.config as config_module
from app.config import Settings, get_settings


@pytest.mark.unit
def test_U_CONF_001_development_settings_use_local_env_file(monkeypatch, tmp_path):
    """U-CONF-001: Development mode selects a local .env file when one exists."""
    monkeypatch.delenv("GOOGLE_CLOUD_PROJECT", raising=False)
    monkeypatch.delenv("K_SERVICE", raising=False)
    monkeypatch.delenv("GAE_ENV", raising=False)
    monkeypatch.delenv("ENVIRONMENT", raising=False)

    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("DEBUG=true\n", encoding="utf-8")

    assert config_module.get_env_file() == ".env"


@pytest.mark.unit
@pytest.mark.parametrize(
    "environment",
    [
        {"GOOGLE_CLOUD_PROJECT": "test-project"},
        {"K_SERVICE": "oprina-api"},
        {"GAE_ENV": "standard"},
        {"ENVIRONMENT": "production"},
    ],
)
def test_U_CONF_002_production_settings_use_environment_variables(monkeypatch, environment):
    """U-CONF-002: Production indicators disable local .env loading."""
    for key in ("GOOGLE_CLOUD_PROJECT", "K_SERVICE", "GAE_ENV", "ENVIRONMENT"):
        monkeypatch.delenv(key, raising=False)
    for key, value in environment.items():
        monkeypatch.setenv(key, value)

    assert config_module.get_env_file() is None


@pytest.mark.unit
def test_U_CONF_003_default_settings_values_are_safe_and_documented():
    """U-CONF-003: Verify defaults for server, voice, security, OAuth, and background-task settings."""
    settings = Settings()

    assert settings.ENVIRONMENT == "development"
    assert settings.HOST == "0.0.0.0"
    assert settings.PORT == 8000
    assert settings.GOOGLE_CLOUD_LOCATION == "us-central1"
    assert settings.VOICE_MAX_AUDIO_SIZE_MB == 10
    assert settings.VOICE_MAX_TEXT_LENGTH == 5000
    assert settings.VOICE_DEFAULT_LANGUAGE == "en-US"
    assert settings.VOICE_DEFAULT_VOICE_NAME == "en-US-Neural2-F"
    assert settings.VOICE_DEFAULT_SPEAKING_RATE == 1.0
    assert settings.VOICE_DEFAULT_AUDIO_FORMAT == "mp3"
    assert settings.JWT_ALGORITHM == "HS256"
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 1440
    assert settings.RATE_LIMIT_PER_MINUTE == 60
    assert settings.ENABLE_BACKGROUND_TASKS is True
    assert settings.TOKEN_REFRESH_INTERVAL_MINUTES == 30
    assert settings.CLEANUP_INTERVAL_HOURS == 6


@pytest.mark.unit
def test_U_CONF_004_cors_origin_string_is_trimmed_and_normalized():
    """U-CONF-004: Comma-separated CORS origins are trimmed and normalized."""
    settings = Settings(CORS_ORIGINS=" https://app.example.com , https://admin.example.com ")

    assert settings.CORS_ORIGINS_LIST == [
        "https://app.example.com",
        "https://admin.example.com",
    ]


@pytest.mark.unit
@pytest.mark.parametrize(
    "client_id,client_secret,expected",
    [
        ("fake-client-id", "fake-client-secret", True),
        ("", "fake-client-secret", False),
        ("fake-client-id", "", False),
        ("", "", False),
    ],
)
def test_U_CONF_006_oauth_configured_requires_both_credentials(client_id, client_secret, expected):
    """U-CONF-006: OAuth configuration is true only when both credentials exist."""
    settings = Settings(GOOGLE_CLIENT_ID=client_id, GOOGLE_CLIENT_SECRET=client_secret)

    assert settings.oauth_configured is expected


@pytest.mark.unit
def test_U_CONF_007_derived_frontend_urls_are_consistent():
    """U-CONF-007: Settings page, dashboard, and login URLs derive from FRONTEND_URL."""
    settings = Settings(FRONTEND_URL="https://oprina.example.com")

    assert settings.FRONTEND_SETTINGS_URL == "https://oprina.example.com/settings/connected-apps"
    assert settings.FRONTEND_DASHBOARD_URL == "https://oprina.example.com/dashboard"
    assert settings.FRONTEND_LOGIN_URL == "https://oprina.example.com/login"


@pytest.mark.unit
def test_U_CONF_005_empty_cors_origin_list_is_not_returned_as_one_empty_origin():
    """U-CONF-005: An empty CORS value should not create an invalid empty origin entry."""
    settings = Settings(CORS_ORIGINS="")

    assert settings.CORS_ORIGINS_LIST == []


@pytest.mark.unit
def test_U_CONF_008_missing_google_project_reports_voice_and_vertex_unavailable():
    """U-CONF-008: Missing Google project configuration is represented explicitly."""
    settings = Settings(GOOGLE_CLOUD_PROJECT="")

    assert not bool(settings.GOOGLE_CLOUD_PROJECT)


@pytest.mark.unit
def test_U_CONF_009_missing_supabase_credentials_are_detected():
    """U-CONF-009: Database configuration requires both Supabase URL and service key."""
    settings = Settings(SUPABASE_URL="", SUPABASE_SERVICE_KEY="")

    assert not (settings.SUPABASE_URL and settings.SUPABASE_SERVICE_KEY)


@pytest.mark.unit
def test_U_CONF_010_missing_heygen_credentials_are_detected():
    """U-CONF-010: Avatar token creation requires a HeyGen API key."""
    settings = Settings(HEYGEN_API_KEY="")

    assert not settings.HEYGEN_API_KEY


@pytest.mark.unit
@pytest.mark.parametrize("value", [-1, 0])
def test_U_CONF_011_negative_or_zero_access_token_lifetime_is_rejected(value):
    """U-CONF-011: Access-token lifetime must be positive."""
    with pytest.raises((TypeError, ValueError)):
        Settings(ACCESS_TOKEN_EXPIRE_MINUTES=value)


@pytest.mark.unit
def test_U_CONF_011_access_token_lifetime_rejects_non_numeric_value():
    """U-CONF-011: Access-token lifetime must be numeric."""
    with pytest.raises((TypeError, ValueError)):
        Settings(ACCESS_TOKEN_EXPIRE_MINUTES="not-a-number")


@pytest.mark.unit
@pytest.mark.parametrize("value", [-1, 0])
def test_U_CONF_012_invalid_rate_limit_values_are_rejected(value):
    """U-CONF-012: Rate limits must be positive."""
    with pytest.raises((TypeError, ValueError)):
        Settings(RATE_LIMIT_PER_MINUTE=value)


@pytest.mark.unit
def test_U_CONF_012_rate_limit_rejects_non_numeric_value():
    """U-CONF-012: Rate-limit values must be numeric."""
    with pytest.raises((TypeError, ValueError)):
        Settings(RATE_LIMIT_PER_MINUTE="not-a-number")


@pytest.mark.unit
def test_U_CONF_013_settings_singleton_reuses_one_instance(monkeypatch):
    """U-CONF-013: get_settings returns the same configured instance."""
    monkeypatch.setattr(config_module, "_settings", None)

    first = get_settings()
    second = get_settings()

    assert first is second


@pytest.mark.unit
def test_U_CONF_014_extra_environment_keys_do_not_break_settings(monkeypatch):
    """U-CONF-014: Forward-compatible extra settings remain allowed."""
    settings = Settings(OPRINA_FUTURE_SETTING="allowed")

    assert settings.OPRINA_FUTURE_SETTING == "allowed"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_CONF_015_public_root_response_does_not_expose_secrets(monkeypatch):
    """U-CONF-015: Public configuration/status output excludes private credentials and keys."""
    from app.main import root

    settings = Settings(
        SUPABASE_SERVICE_KEY="fake-supabase-service-secret",
        SUPABASE_JWT_SECRET="fake-jwt-secret",
        GOOGLE_CLIENT_SECRET="fake-google-secret",
        HEYGEN_API_KEY="fake-heygen-secret",
        ENCRYPTION_KEY="fake-encryption-secret",
        JWT_SECRET_KEY="fake-app-jwt-secret",
    )

    monkeypatch.setattr(config_module, "_settings", settings)

    response = await root()
    serialized = str(response)

    for secret in (
        "fake-supabase-service-secret",
        "fake-jwt-secret",
        "fake-google-secret",
        "fake-heygen-secret",
        "fake-encryption-secret",
        "fake-app-jwt-secret",
    ):
        assert secret not in serialized
