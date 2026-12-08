import pytest

from app.core.integrations.speech.speech_to_text import SpeechToTextService
from app.core.integrations.speech.text_to_speech import TextToSpeechService


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_stt_provider_failure_returns_failed_result(monkeypatch):
    service = SpeechToTextService()

    class BrokenClient:
        def recognize(self, **kwargs):
            raise TimeoutError("provider timeout")

    service.client = BrokenClient()
    result = await service.transcribe_audio(b"fake-audio", "webm")
    assert result["success"] is False


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_tts_provider_failure_returns_failed_result(monkeypatch):
    service = TextToSpeechService()

    class BrokenClient:
        def synthesize_speech(self, **kwargs):
            raise TimeoutError("provider timeout")

    service.client = BrokenClient()
    result = await service.synthesize_speech("Hello")
    assert result["success"] is False


@pytest.mark.resilience
@pytest.mark.parametrize("text", ["", "   ", "x" * 5001])
@pytest.mark.asyncio
async def test_tts_rejects_invalid_text(text):
    service = TextToSpeechService()
    service.client = None
    result = await service.synthesize_speech(text)
    assert result["success"] is False


@pytest.mark.resilience
@pytest.mark.asyncio
async def test_oversized_audio_is_rejected():
    service = SpeechToTextService()
    service.client = object()
    result = await service.transcribe_audio(b"0" * (10 * 1024 * 1024 + 1), "wav")
    assert result["success"] is False
