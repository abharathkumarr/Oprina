"""Additional source-level contracts for Section 3.20 frontend components."""

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "frontend" / "src"


@pytest.mark.unit
@pytest.mark.parametrize(
    "relative_path,required_tokens",
    [
        ("components/ProtectedRoute.tsx", ["loading", "Navigate", "login"]),
        ("components/ConversationDisplay.tsx", ["messages", "activeSessionId", "Loading...", "Ready to chat!"]),
        ("components/Sidebar.tsx", ["onNewChat", "onSessionSelect", "onSessionDelete", "onSessionUpdate"]),
        ("components/VoiceControls.tsx", ["onStartListening", "onStopListening", "onToggleMute", "isListening"]),
        ("components/StaticAvatar.tsx", ["retryInitialization", "onAvatarStartTalking", "onAvatarStopTalking"]),
        ("components/HeyGenAvatar.tsx", ["createStartAvatar", "stopAvatar", "speak"]),
        ("components/QuotaDisplay.tsx", ["quota", "remaining", "exhausted"]),
        ("pages/settings/ConnectedAppsSettings.tsx", ["Gmail", "Google Calendar", "disconnect", "connect"]),
        ("pages/settings/ProfileSettings.tsx", ["full_name", "preferred_name", "work_type", "ai_preferences"]),
        ("pages/settings/AccountSettings.tsx", ["password", "delete"]),
        ("pages/PublicContactPage.tsx", ["fullName", "email", "message"]),
        ("pages/LoginPage.tsx", ["login", "password"]),
        ("pages/SignupPage.tsx", ["signup", "password"]),
        ("pages/ResetPasswordPage.tsx", ["reset", "password"]),
    ],
)
def test_U_FE_COMP_source_contract(relative_path, required_tokens):
    """Section 3.20 source contracts verify that major component behavior surfaces exist."""
    path = SRC / relative_path
    assert path.exists()
    content = path.read_text(encoding="utf-8")
    lowered = content.lower()
    for token in required_tokens:
        assert token.lower() in lowered
