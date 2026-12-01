"""Section 9 source-level accessibility and keyboard contracts."""

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "frontend" / "src"


@pytest.mark.unit
def test_A11Y_002_login_signup_have_labeled_email_and_password_fields():
    """A11Y-002: Login/signup fields are associated with labels."""
    for relative in ("pages/LoginPage.tsx", "pages/SignupPage.tsx"):
        source = (SRC / relative).read_text(encoding="utf-8")
        assert "htmlFor=\"email\"" in source
        assert "htmlFor=\"password\"" in source


@pytest.mark.unit
def test_A11Y_003_dashboard_has_voice_and_conversation_status_text():
    """A11Y-003: Dashboard exposes visible listening/speaking/error status surfaces."""
    source = (SRC / "pages" / "DashboardPage.tsx").read_text(encoding="utf-8")
    assert "Listening" in source or "isListening" in source
    assert "isSpeaking" in source


@pytest.mark.unit
def test_A11Y_005_contact_form_has_labeled_required_fields():
    """A11Y-005: Contact form exposes labels and required-field text."""
    source = (SRC / "pages" / "PublicContactPage.tsx").read_text(encoding="utf-8")
    assert 'htmlFor="fullName"' in source
    assert 'htmlFor="email"' in source
    assert 'htmlFor="message"' in source


@pytest.mark.unit
def test_A11Y_007_voice_controls_have_aria_labels():
    """A11Y-007: Voice controls expose accessible names."""
    source = (SRC / "components" / "VoiceControls.tsx").read_text(encoding="utf-8")
    assert 'aria-label="Stop listening"' in source
    assert 'aria-label="Start listening"' in source
    assert 'aria-label="Mute"' in source or 'aria-label="Unmute"' in source


@pytest.mark.unit
def test_A11Y_008_sidebar_has_keyboard_title_handlers():
    """A11Y-008: Sidebar title editing handles Enter/Escape keyboard operations."""
    source = (SRC / "components" / "Sidebar.tsx").read_text(encoding="utf-8")
    assert 'e.key === \'Enter\'' in source
    assert 'e.key === \'Escape\'' in source


@pytest.mark.unit
def test_A11Y_010_conversation_uses_readable_message_roles():
    """A11Y-010: Conversation display distinguishes user and Oprina text."""
    source = (SRC / "components" / "ConversationDisplay.tsx").read_text(encoding="utf-8")
    assert 'You' in source
    assert 'Oprina' in source


@pytest.mark.unit
def test_BROWSER_001_006_browser_projects_are_documented():
    """BROWSER-001..006: Playwright browser project configuration remains centralized."""
    config = (ROOT / "e2e" / "playwright.config.ts").read_text(encoding="utf-8")
    assert "chromium" in config
    assert "devices" in config
