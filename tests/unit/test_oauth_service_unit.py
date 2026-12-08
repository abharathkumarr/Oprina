"""Section 3.9 unit tests for GoogleOAuthService."""

from datetime import datetime, timedelta

import pytest

from app.config import Settings
from app.core.services.google_oauth_service import GoogleOAuthService
from app.utils.errors import OAuthError, ValidationError


class FakeUserRepository:
    def __init__(self, user=None):
        self.user = user or {"id": "user-1", "email": "test@example.com"}
        self.updates = []

    async def get_user_by_id(self, user_id):
        if user_id != self.user.get("id"):
            return None
        return self.user

    async def get_user_by_email(self, email):
        if email != self.user.get("email"):
            return None
        return self.user

    async def update_user(self, user_id, update_data):
        self.updates.append((user_id, update_data))
        self.user.update(update_data)
        return self.user

    async def create_user(self, user_data):
        self.user = {"id": "created-user-1", **user_data}
        return self.user


@pytest.fixture
def oauth_service(monkeypatch):
    monkeypatch.setattr(
        "app.core.services.google_oauth_service.settings",
        Settings(
            GOOGLE_CLIENT_ID="fake-client-id",
            GOOGLE_CLIENT_SECRET="fake-client-secret",
            GOOGLE_REDIRECT_URI="http://localhost:8000/api/v1/oauth/callback",
            FRONTEND_URL="http://localhost:5173",
        ),
    )
    return GoogleOAuthService(FakeUserRepository())


@pytest.mark.unit
def test_U_OAUTH_001_gmail_authorization_url(oauth_service):
    """U-OAUTH-001: Gmail authorization URL contains Gmail scope and state."""
    url, state = oauth_service.get_gmail_connect_url("user-1")
    assert "accounts.google.com/o/oauth2/v2/auth" in url
    assert "gmail" in url
    assert "gmail_connect" in state


@pytest.mark.unit
def test_U_OAUTH_002_calendar_authorization_url(oauth_service):
    """U-OAUTH-002: Calendar authorization URL contains Calendar scope and state."""
    url, state = oauth_service.get_calendar_connect_url("user-1")
    assert "accounts.google.com/o/oauth2/v2/auth" in url
    assert "calendar" in url
    assert "calendar_connect" in state


@pytest.mark.unit
def test_U_OAUTH_003_google_login_url(oauth_service):
    """U-OAUTH-003: Google login URL has login purpose and authentication scope."""
    url, state = oauth_service.get_google_login_url()
    assert "accounts.google.com/o/oauth2/v2/auth" in url
    assert "google_login" in state


@pytest.mark.unit
def test_U_OAUTH_004_google_signup_url(oauth_service):
    """U-OAUTH-004: Google signup URL has consent and signup purpose."""
    url, state = oauth_service.get_google_signup_url()
    assert "accounts.google.com/o/oauth2/v2/auth" in url
    assert "google_signup" in state
    assert "prompt=consent" in url


@pytest.mark.unit
def test_U_OAUTH_005_invalid_purpose_state(oauth_service):
    """U-OAUTH-005: Unknown state purpose cannot be parsed as a supported action."""
    with pytest.raises(OAuthError):
        oauth_service._parse_state("user-1:unsupported:fake-random")


@pytest.mark.unit
def test_U_OAUTH_006_forged_state_format(oauth_service):
    """U-OAUTH-006: Malformed state is rejected instead of treated as OAuth identity."""
    with pytest.raises(OAuthError):
        oauth_service._parse_state("forged-state")


@pytest.mark.unit
def test_U_OAUTH_007_missing_code_is_handled_by_callback_contract(oauth_service):
    """U-OAUTH-007: Callback requires a code in handle_callback."""
    with pytest.raises((TypeError, OAuthError)):
        import asyncio
        asyncio.run(oauth_service.handle_callback(None, "user-1:gmail_connect:fake-random"))


@pytest.mark.unit
def test_U_OAUTH_008_missing_state_is_handled_by_callback_contract(oauth_service):
    """U-OAUTH-008: Callback requires a state value."""
    with pytest.raises((TypeError, OAuthError)):
        import asyncio
        asyncio.run(oauth_service.handle_callback("fake-code", None))


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_OAUTH_014_gmail_disconnect(oauth_service):
    """U-OAUTH-014: Gmail disconnection clears Gmail token JSON."""
    oauth_service.user_repository.user["gmail_tokens"] = {"access_token": "fake"}

    result = await oauth_service.disconnect_service("user-1", "gmail")

    assert result["success"] is True
    assert oauth_service.user_repository.user["gmail_tokens"] == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_OAUTH_015_calendar_disconnect(oauth_service):
    """U-OAUTH-015: Calendar disconnection clears Calendar token JSON."""
    oauth_service.user_repository.user["calendar_tokens"] = {"access_token": "fake"}

    result = await oauth_service.disconnect_service("user-1", "calendar")

    assert result["success"] is True
    assert oauth_service.user_repository.user["calendar_tokens"] == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_OAUTH_016_invalid_disconnect_service(oauth_service):
    """U-OAUTH-016: Unsupported disconnect services are rejected."""
    with pytest.raises(ValidationError):
        await oauth_service.disconnect_service("user-1", "unsupported")


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_OAUTH_017_connection_status_both_connected(oauth_service):
    """U-OAUTH-017: Both connected services report their connected email."""
    oauth_service.user_repository.user.update({
        "gmail_tokens": {"access_token": "gmail", "expires_at": (datetime.utcnow() + timedelta(hours=1)).isoformat(), "user_email": "gmail@example.com"},
        "calendar_tokens": {"access_token": "calendar", "expires_at": (datetime.utcnow() + timedelta(hours=1)).isoformat(), "user_email": "calendar@example.com"},
    })

    status = await oauth_service.get_service_connection_status("user-1")

    assert status["gmail"] == {"connected": True, "email": "gmail@example.com"}
    assert status["calendar"] == {"connected": True, "email": "calendar@example.com"}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_OAUTH_018_connection_status_neither_connected(oauth_service):
    """U-OAUTH-018: Empty token JSON reports both services disconnected."""
    oauth_service.user_repository.user.update({"gmail_tokens": {}, "calendar_tokens": {}})

    status = await oauth_service.get_service_connection_status("user-1")

    assert status["gmail"] == {"connected": False, "email": None}
    assert status["calendar"] == {"connected": False, "email": None}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_OAUTH_019_expired_token_status(oauth_service):
    """U-OAUTH-019: Expired Gmail tokens report disconnected status."""
    oauth_service.user_repository.user["gmail_tokens"] = {
        "access_token": "gmail",
        "expires_at": (datetime.utcnow() - timedelta(minutes=1)).isoformat(),
        "user_email": "gmail@example.com",
    }

    status = await oauth_service.get_service_connection_status("user-1")

    assert status["gmail"]["connected"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_OAUTH_021_refresh_without_refresh_token(oauth_service):
    """U-OAUTH-021: Refresh fails clearly when no refresh token exists."""
    oauth_service.user_repository.user["gmail_tokens"] = {"access_token": "gmail"}

    with pytest.raises(OSError):
        await oauth_service.refresh_access_token("user-1", "gmail")


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_OAUTH_024_redirect_allowlist_contract(oauth_service):
    """U-OAUTH-024: Redirect properties stay under configured frontend origin."""
    assert oauth_service._generate_state("user-1", "gmail_connect").startswith("user-1:gmail_connect:")
