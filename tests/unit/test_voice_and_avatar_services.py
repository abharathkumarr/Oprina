import pytest

from app.core.services.avatar_service import AvatarService
from app.core.integrations.speech.speech_to_text import SpeechToTextService
from app.core.integrations.speech.text_to_speech import TextToSpeechService


class FakeAvatarRepository:
    def __init__(self, quota=None):
        self.quota = quota or {
            "can_create_session": True,
            "total_seconds_used": 0,
            "remaining_seconds": 900,
            "quota_exhausted": False,
            "quota_percentage": 0.0,
        }

    async def check_quota_limits(self, user_id):
        return self.quota

    async def get_session_by_heygen_id(self, session_id):
        return None

    async def create_session(self, user_id, session_id, avatar_name):
        return {"id": "db-avatar-1", "status": "active", "started_at": "2026-11-30T00:00:00", "user_id": user_id}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_avatar_service_allows_available_quota():
    service = AvatarService(FakeAvatarRepository())
    result = await service.can_user_create_session("user-1")
    assert result["can_create"] is True


@pytest.mark.unit
@pytest.mark.asyncio
async def test_avatar_service_denies_exhausted_quota():
    quota = {
        "can_create_session": False,
        "total_seconds_used": 900,
        "remaining_seconds": 0,
        "quota_exhausted": True,
        "quota_percentage": 100.0,
    }
    service = AvatarService(FakeAvatarRepository(quota))
    result = await service.can_user_create_session("user-1")
    assert result["can_create"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_avatar_service_starts_with_default_avatar():
    service = AvatarService(FakeAvatarRepository())
    result = await service.start_session("user-1", "heygen-1", "")
    assert result["success"] is True
    assert result["heygen_session_id"] == "heygen-1"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_avatar_service_rejects_missing_heygen_id():
    from app.utils.errors import ValidationError
    service = AvatarService(FakeAvatarRepository())
    with pytest.raises(ValidationError):
        await service.start_session("user-1", "", "avatar")


@pytest.mark.unit
def test_speech_format_mapping():
    service = SpeechToTextService()
    assert service._get_encoding_from_format("webm") == service._get_encoding_from_format("WEBM")


@pytest.mark.unit
@pytest.mark.asyncio
async def test_speech_empty_audio_is_rejected():
    service = SpeechToTextService()
    result = await service.transcribe_audio(b"")
    assert result["success"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_speech_fallback_is_explicit():
    service = SpeechToTextService()
    service.client = None
    result = await service.transcribe_audio(b"fake-audio")
    assert result["success"] is True
    assert result["service"] == "fallback"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_tts_empty_text_is_rejected():
    service = TextToSpeechService()
    result = await service.synthesize_speech("   ")
    assert result["success"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_tts_fallback_is_explicit():
    service = TextToSpeechService()
    service.client = None
    result = await service.synthesize_speech("Hello")
    assert result["success"] is True
    assert result["service"] == "fallback"
    assert result["audio_content"] == ""
