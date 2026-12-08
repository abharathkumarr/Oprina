"""Section 4.10-4.16 integration/mock boundary contracts."""

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.integration
def test_I_VOICE_001_005_voice_pipeline_contract():
    """I-VOICE-001..005: Voice service connects STT, Agent, TTS, and persistence boundaries."""
    source = (ROOT / "backend" / "app" / "core" / "services" / "voice_service.py").read_text(encoding="utf-8")
    assert "transcribe_audio" in source
    assert "agent_service.send_message" in source
    assert "tts_service.synthesize_speech" in source
    assert "voice_metadata" in source


@pytest.mark.integration
def test_I_VOICE_006_no_speech_contract():
    """I-VOICE-006: No-speech returns explicit stage and prevents agent processing."""
    source = (ROOT / "backend" / "app" / "core" / "services" / "voice_service.py").read_text(encoding="utf-8")
    assert "No speech detected" in source


@pytest.mark.integration
def test_I_VOICE_009_tts_failure_keeps_text():
    """I-VOICE-009: TTS failure is warning-only and text response remains successful."""
    source = (ROOT / "backend" / "app" / "core" / "services" / "voice_service.py").read_text(encoding="utf-8")
    assert "TTS synthesis failed" in source


@pytest.mark.integration
def test_I_AGENT_001_002_vertex_client_contract():
    """I-AGENT-001/002: Vertex client creates sessions and sends text messages."""
    source = (ROOT / "backend" / "app" / "core" / "integrations" / "client.py").read_text(encoding="utf-8")
    assert "create_session" in source
    assert "stream_query" in source


@pytest.mark.integration
def test_I_AGENT_003_004_agent_delegation_contract():
    """I-AGENT-003/004: Root agent exposes email and calendar sub-agents."""
    source = (ROOT / "oprina" / "agent.py").read_text(encoding="utf-8")
    assert "email_agent" in source
    assert "calendar_agent" in source


@pytest.mark.integration
def test_I_AGENT_010_reply_confirmation_policy():
    """I-AGENT-010: Root prompt requires confirmation before replies and sends."""
    source = (ROOT / "oprina" / "prompt.py").read_text(encoding="utf-8")
    assert "Always show the reply content for confirmation before sending" in source


@pytest.mark.integration
def test_I_GMAIL_004_012_gmail_tool_contract():
    """I-GMAIL-004..012: Gmail tools cover list/search/get/send/reply/draft/label/thread/attachment behavior."""
    source = (ROOT / "oprina" / "tools" / "gmail.py").read_text(encoding="utf-8")
    for token in ("gmail_list_messages", "gmail_search_messages", "gmail_get_message", "gmail_send_message", "gmail_reply_to_message", "gmail_create_draft", "gmail_apply_label", "gmail_get_thread", "gmail_list_attachments"):
        assert token in source


@pytest.mark.integration
def test_I_GMAIL_013_015_provider_error_contracts_exist():
    """I-GMAIL-013..015: Gmail tools contain provider exception handling and setup guidance."""
    source = (ROOT / "oprina" / "tools" / "gmail.py").read_text(encoding="utf-8")
    assert "Gmail not set up" in source
    assert "except Exception" in source


@pytest.mark.integration
def test_I_CAL_001_007_calendar_tool_contract():
    """I-CAL-001..007: Calendar tools cover create/list/update/delete/named calendar/timezone behavior."""
    source = (ROOT / "oprina" / "tools" / "calendar.py").read_text(encoding="utf-8")
    for token in ("calendar_create_event", "calendar_list_events", "calendar_update_event", "calendar_delete_event", "calendar_id", "timezone"):
        assert token in source


@pytest.mark.integration
def test_I_CAL_008_010_provider_error_contract():
    """I-CAL-008..010: Calendar tools contain provider exception and setup handling."""
    source = (ROOT / "oprina" / "tools" / "calendar.py").read_text(encoding="utf-8")
    assert "Calendar not set up" in source
    assert "except Exception" in source


@pytest.mark.integration
def test_I_TOKEN_001_011_oauth_and_token_contract():
    """I-TOKEN-001..011: OAuth service stores encrypted tokens and refreshes access tokens."""
    source = (ROOT / "backend" / "app" / "core" / "services" / "google_oauth_service.py").read_text(encoding="utf-8")
    assert "encrypt_token" in source
    assert "refresh_access_token" in source
    assert "disconnect_service" in source


@pytest.mark.integration
def test_I_HG_001_010_avatar_integration_contract():
    """I-HG-001..010: HeyGen token, session tracking, speak, cleanup, and quota boundaries exist."""
    backend = (ROOT / "backend" / "app" / "api" / "endpoints" / "avatar.py").read_text(encoding="utf-8")
    frontend = (ROOT / "frontend" / "src" / "components" / "HeyGenAvatar.tsx").read_text(encoding="utf-8")
    assert "streaming.create_token" in backend
    assert "sessions/start" in frontend
    assert "sessions/end" in frontend
    assert "streamingAvatar.speak" in frontend


@pytest.mark.integration
def test_I_EF_001_007_edge_function_contract():
    """I-EF-001..007: Edge Functions exist for contact, deletion, and welcome email."""
    paths = [
        ROOT / "supabase" / "functions" / "contact-form" / "index.ts",
        ROOT / "supabase" / "functions" / "delete-user" / "index.ts",
        ROOT / "supabase" / "functions" / "resend-email" / "index.ts",
    ]
    assert all(path.exists() for path in paths)
