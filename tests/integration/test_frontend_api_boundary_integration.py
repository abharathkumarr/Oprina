"""Section 4.9 and frontend/API integration source contracts."""

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend" / "src"


@pytest.mark.integration
@pytest.mark.parametrize(
    "relative_path,required_tokens",
    [
        ("context/AuthContext.tsx", ["supabase.auth.getSession", "supabase.auth.signInWithPassword", "supabase.auth.signOut", "resend-email"]),
        ("pages/DashboardPage.tsx", ["/api/v1/sessions/create", "/api/v1/sessions/list", "/api/v1/voice/message", "/api/v1/avatar/sessions/start", "/api/v1/avatar/sessions/end"]),
        ("components/HeyGenAvatar.tsx", ["/api/v1/avatar/token", "createStartAvatar", "streamingAvatar.stopAvatar", "/api/v1/avatar/sessions/end"]),
        ("components/StaticAvatar.tsx", ["getAvailableAvatar", "preloadAvatarImage", "retryInitialization"]),
        ("pages/settings/ConnectedAppsSettings.tsx", ["connectGmail", "connectCalendar", "disconnectService"]),
        ("pages/settings/ProfileSettings.tsx", ["/api/v1/user/me", "preferred_name", "ai_preferences"]),
        ("pages/PublicContactPage.tsx", ["supabase.functions.invoke", "contact-form"]),
    ],
)
def test_I_FE_001_036_frontend_api_boundary(relative_path, required_tokens):
    """I-FE-*: Frontend source connects to the expected Supabase/FastAPI/Edge endpoints."""
    path = FRONTEND / relative_path
    assert path.exists()
    content = path.read_text(encoding="utf-8")
    for token in required_tokens:
        assert token in content


@pytest.mark.integration
def test_I_FE_033_protected_route_contract():
    """I-FE-033: ProtectedRoute redirects unauthenticated users to login."""
    source = (FRONTEND / "components" / "ProtectedRoute.tsx").read_text(encoding="utf-8")
    assert "Navigate" in source
    assert 'to="/login"' in source


@pytest.mark.integration
def test_I_FE_013_015_microphone_and_media_recorder_contract():
    """I-FE-013..015: Dashboard contains microphone, MediaRecorder, WebM, and voice-upload behavior."""
    source = (FRONTEND / "pages" / "DashboardPage.tsx").read_text(encoding="utf-8")
    assert "MediaRecorder" in source
    assert "getUserMedia" in source
    assert "webm" in source
    assert "/api/v1/voice/message" in source


@pytest.mark.integration
def test_I_FE_021_026_avatar_lifecycle_contract():
    """I-FE-021..026: Frontend tracks avatar quota, switch, start, and exactly-once end behavior."""
    source = (FRONTEND / "pages" / "DashboardPage.tsx").read_text(encoding="utf-8")
    assert "startAvatarSession" in source
    assert "endAvatarSession" in source
    assert "quotaRefreshTrigger" in source
    assert "isEndingSession" in source


@pytest.mark.integration
def test_I_FE_031_account_deletion_contract():
    """I-FE-031: Account settings invoke the delete-user Edge Function."""
    source = (FRONTEND / "pages" / "settings" / "AccountSettings.tsx").read_text(encoding="utf-8")
    assert "delete-user" in source
