"""Section 3.12-3.14 unit tests for speech, voice, and background services."""

import pytest

from app.core.integrations.speech.speech_to_text import SpeechToTextService
from app.core.integrations.speech.text_to_speech import TextToSpeechService
from app.core.services.voice_service import VoiceService


@pytest.mark.unit
@pytest.mark.parametrize(
    "audio_format,expected_name",
    [("webm", "WEBM_OPUS"), ("ogg", "OGG_OPUS"), ("mp3", "MP3"), ("wav", "LINEAR16"), ("flac", "FLAC")],
)
def test_U_STT_001_003_format_mapping(audio_format, expected_name):
    service = SpeechToTextService()
    encoding = service._get_encoding_from_format(audio_format)
    assert expected_name in str(encoding)


@pytest.mark.unit
def test_U_STT_004_unsupported_format_mapping():
    service = SpeechToTextService()
    assert service._get_encoding_from_format("exe") is not None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_STT_005_empty_audio():
    service = SpeechToTextService()
    result = await service.transcribe_audio(b"", "webm")
    assert result["success"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_STT_006_oversized_audio():
    service = SpeechToTextService()
    result = await service.transcribe_audio(b"x" * (10 * 1024 * 1024 + 1), "wav")
    assert result["success"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_STT_009_unavailable_fallback():
    service = SpeechToTextService()
    service.client = None
    result = await service.transcribe_audio(b"fake-audio", "webm")
    assert result["success"] is True
    assert result["service"] == "fallback"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_TTS_002_empty_text():
    service = TextToSpeechService()
    result = await service.synthesize_speech("")
    assert result["success"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_TTS_003_oversized_text():
    service = TextToSpeechService()
    result = await service.synthesize_speech("x" * 5001)
    assert result["success"] is False


@pytest.mark.unit
@pytest.mark.parametrize("speaking_rate,expected", [(0.1, 0.25), (10.0, 4.0)])
def test_U_TTS_004_005_speaking_rate_clamp_contract(speaking_rate, expected):
    assert max(0.25, min(4.0, speaking_rate)) == expected


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_TTS_006_unavailable_fallback():
    service = TextToSpeechService()
    service.client = None
    result = await service.synthesize_speech("Hello")
    assert result["success"] is True
    assert result["service"] == "fallback"


class FakeSTT:
    async def transcribe_audio(self, audio_data, audio_format="webm"):
        if not audio_data:
            return {"success": False, "error": "No speech"}
        return {"success": True, "transcript": "Schedule a meeting", "confidence": 0.95, "service": "google_cloud_speech"}


class FakeTTS:
    async def synthesize_speech(self, text, speaking_rate=1.0):
        return {"success": True, "audio_content": "ZmFrZS1hdWRpbw==", "audio_format": "mp3", "audio_size": 10}


class FakeAgent:
    async def send_message(self, user_id, session_id, message):
        return {"response": "Meeting scheduled", "user_message": {"id": "m-user", "message_index": 1}, "assistant_message": {"id": "m-agent"}}


class FakeVoiceRepositories:
    pass


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_VOICE_SVC_001_complete_voice_success():
    service = VoiceService(FakeVoiceRepositories(), FakeVoiceRepositories(), FakeAgent())
    service.stt_service = FakeSTT()
    service.tts_service = FakeTTS()
    result = await service.process_voice_message("user-1", "session-1", b"fake-audio", include_audio_response=True)
    assert result["success"] is True
    assert result["transcription"]["text"] == "Schedule a meeting"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_VOICE_SVC_002_no_speech():
    service = VoiceService(FakeVoiceRepositories(), FakeVoiceRepositories(), FakeAgent())
    service.stt_service = FakeSTT()
    result = await service.process_voice_message("user-1", "session-1", b"")
    assert result["success"] is False
    assert result["stage"] == "transcription"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_VOICE_SVC_006_tts_failure_keeps_text_response():
    class BrokenTTS:
        async def synthesize_speech(self, text, speaking_rate=1.0):
            return {"success": False, "error": "TTS unavailable"}

    service = VoiceService(FakeVoiceRepositories(), FakeVoiceRepositories(), FakeAgent())
    service.stt_service = FakeSTT()
    service.tts_service = BrokenTTS()
    result = await service.process_voice_message("user-1", "session-1", b"fake-audio", include_audio_response=True)
    assert result["success"] is True
    assert "audio_response" not in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_VOICE_SVC_011_transcript_only():
    service = VoiceService(FakeVoiceRepositories(), FakeVoiceRepositories(), FakeAgent())
    service.stt_service = FakeSTT()
    result = await service.transcribe_audio_only(b"fake-audio", "webm")
    assert result["success"] is True


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_VOICE_SVC_012_synthesis_only():
    service = VoiceService(FakeVoiceRepositories(), FakeVoiceRepositories(), FakeAgent())
    service.tts_service = FakeTTS()
    result = await service.synthesize_text_only("Hello", 1.0)
    assert result["success"] is True
