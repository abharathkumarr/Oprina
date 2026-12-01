import pytest
from pydantic import ValidationError

from app.api.models.requests.sessions import UpdateSessionRequest, SessionListRequest
from app.api.models.requests.voice import SynthesisRequest, VoiceMessageRequest
from app.api.models.requests.avatar import StartSessionRequest, EndSessionRequest, SessionStatusRequest


@pytest.mark.unit
def test_update_session_title_valid():
    model = UpdateSessionRequest(title="  Gmail Inbox  ")
    assert model.title == "Gmail Inbox"


@pytest.mark.unit
@pytest.mark.parametrize("title", ["", "   ", "x" * 21])
def test_update_session_title_invalid(title):
    with pytest.raises(ValidationError):
        UpdateSessionRequest(title=title)


@pytest.mark.unit
def test_session_list_limit_bounds():
    assert SessionListRequest(limit=1).limit == 1
    assert SessionListRequest(limit=100).limit == 100
    with pytest.raises(ValidationError):
        SessionListRequest(limit=0)
    with pytest.raises(ValidationError):
        SessionListRequest(limit=101)


@pytest.mark.unit
def test_synthesis_request_validation():
    assert SynthesisRequest(text="Hello", speaking_rate=1.0).speaking_rate == 1.0
    with pytest.raises(ValidationError):
        SynthesisRequest(text="", speaking_rate=1.0)
    with pytest.raises(ValidationError):
        SynthesisRequest(text="Hello", speaking_rate=0.1)
    with pytest.raises(ValidationError):
        SynthesisRequest(text="Hello", speaking_rate=4.1)


@pytest.mark.unit
@pytest.mark.parametrize("audio_format", ["webm", "WEBM", "wav", "mp3", "flac", "ogg"])
def test_voice_format_is_normalized(audio_format):
    model = VoiceMessageRequest(session_id="session-1", audio_format=audio_format)
    assert model.audio_format == audio_format.lower()


@pytest.mark.unit
def test_voice_format_is_allowlisted():
    with pytest.raises(ValidationError):
        VoiceMessageRequest(session_id="session-1", audio_format="exe")


@pytest.mark.unit
def test_avatar_request_models_validate_required_ids():
    assert StartSessionRequest(heygen_session_id="hg-1").heygen_session_id == "hg-1"
    assert EndSessionRequest(heygen_session_id="hg-1").heygen_session_id == "hg-1"
    assert SessionStatusRequest(heygen_session_id="hg-1").heygen_session_id == "hg-1"
    with pytest.raises(ValidationError):
        StartSessionRequest(heygen_session_id="")
