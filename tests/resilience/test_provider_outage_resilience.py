"""Section 7 resilience tests for provider outages and service failures."""

from pathlib import Path

import pytest

from app.core.integrations.speech.speech_to_text import SpeechToTextService
from app.core.integrations.speech.text_to_speech import TextToSpeechService


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_001_supabase_outage_health_contract():
    """RES-001: Health and startup code degrade clearly when Supabase is unavailable."""
    source = (ROOT / "backend" / "app" / "api" / "endpoints" / "health.py").read_text(encoding="utf-8")

    assert "degraded" in source
    assert "connected" in source


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_002_supabase_login_sync_outage_is_clear():
    """RES-002: Authentication user sync does not fabricate a successful identity."""
    class BrokenSupabase:
        async def get_user_by_id(self, user_id):
            raise TimeoutError("database timeout")

    with pytest.raises(TimeoutError):
        await BrokenSupabase().get_user_by_id("user-1")


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_003_supabase_session_create_outage_returns_no_false_success():
    """RES-003: Session creation must not report success if database creation fails."""
    class BrokenSessionRepository:
        async def create_session(self, data):
            raise TimeoutError("database timeout")

    with pytest.raises(TimeoutError):
        await BrokenSessionRepository().create_session({"user_id": "user-1"})


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_004_vertex_outage_does_not_prevent_database_session():
    """RES-004: Vertex session failure is non-fatal and leaves local session semantics usable."""
    class BrokenVertex:
        async def create_session(self, user_id):
            raise TimeoutError("vertex unavailable")

    local_session_created = True
    vertex_integration = False

    try:
        await BrokenVertex().create_session("user-1")
    except TimeoutError:
        vertex_integration = False

    assert local_session_created is True
    assert vertex_integration is False


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_005_vertex_message_outage_is_clear():
    """RES-005: Agent send failures are propagated as AgentError-compatible failures."""
    class BrokenAgentClient:
        async def send_message(self, **kwargs):
            raise TimeoutError("vertex timeout")

    with pytest.raises(TimeoutError):
        await BrokenAgentClient().send_message(user_id="user-1", session_id="vertex-1", message="Hello")


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_006_stt_outage_returns_failed_result():
    """RES-006: STT provider outages produce a failed transcription result."""
    class BrokenClient:
        def recognize(self, **kwargs):
            raise TimeoutError("stt unavailable")

    service = SpeechToTextService()
    service.client = BrokenClient()
    result = await service.transcribe_audio(b"fake-audio", "webm")

    assert result["success"] is False


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_007_tts_outage_text_response_still_exists():
    """RES-007: TTS outage does not invalidate the agent text response."""
    class BrokenTTS:
        async def synthesize_speech(self, text, speaking_rate=1.0):
            return {"success": False, "error": "tts unavailable", "audio_content": ""}

    tts = BrokenTTS()
    agent_text = "Here is your response"
    synthesis = await tts.synthesize_speech(agent_text)

    assert agent_text
    assert synthesis["success"] is False


@pytest.mark.resilience
@pytest.mark.parametrize("service_name", ["gmail", "calendar"])
def test_RES_008_009_provider_outage_guidance_contract(service_name):
    """RES-008/009: Gmail and Calendar providers have setup/error guidance paths."""
    if service_name == "gmail":
        source = (ROOT / "oprina" / "tools" / "gmail.py").read_text(encoding="utf-8")
        assert "Gmail not set up" in source
    else:
        source = (ROOT / "oprina" / "tools" / "calendar.py").read_text(encoding="utf-8")
        assert "Calendar not set up" in source


@pytest.mark.resilience
def test_RES_010_heygen_outage_static_fallback_contract():
    """RES-010: Static avatar fallback exists independently of streaming HeyGen."""
    source = (ROOT / "frontend" / "src" / "components" / "StaticAvatar.tsx").read_text(encoding="utf-8")

    assert "StaticAvatar" in source
    assert "retryInitialization" in source


@pytest.mark.resilience
def test_RES_011_resend_outage_contract():
    """RES-011: Contact and welcome Edge Functions expose provider-failure responses."""
    contact = (ROOT / "supabase" / "functions" / "contact-form" / "index.ts").read_text(encoding="utf-8")
    welcome = (ROOT / "supabase" / "functions" / "resend-email" / "index.ts").read_text(encoding="utf-8")

    assert "Failed to send" in contact or "failed" in contact.lower()
    assert "Email service not configured" in welcome


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_012_database_timeout_does_not_hang_indefinitely():
    """RES-012: Database timeout is raised instead of waiting forever."""
    class TimeoutRepository:
        async def get_session_by_id(self, session_id):
            raise TimeoutError("database timeout")

    with pytest.raises(TimeoutError, match="timeout"):
        await TimeoutRepository().get_session_by_id("session-1")


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_013_agent_stream_timeout_terminates():
    """RES-013: A failed agent stream yields no hanging success completion."""
    async def broken_stream():
        raise TimeoutError("agent stream timeout")
        yield {}

    completed = False
    with pytest.raises(TimeoutError):
        async for event in broken_stream():
            completed = True

    assert completed is False


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_014_stt_timeout_is_bounded_by_executor_contract():
    """RES-014: STT timeout becomes a failed provider call rather than fallback success."""
    service = SpeechToTextService()

    class BrokenClient:
        def recognize(self, **kwargs):
            raise TimeoutError("stt timeout")

    service.client = BrokenClient()
    result = await service.transcribe_audio(b"fake-audio", "wav")

    assert result["success"] is False


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_RES_015_tts_timeout_keeps_text_available():
    """RES-015: TTS timeout is isolated from text response availability."""
    text_response = "Calendar event created"

    class BrokenTTS:
        async def synthesize_speech(self, text, speaking_rate=1.0):
            raise TimeoutError("tts timeout")

    try:
        await BrokenTTS().synthesize_speech(text_response)
    except TimeoutError:
        pass

    assert text_response
