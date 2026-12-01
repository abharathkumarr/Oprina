"""Section 4.4-4.7 integration tests for session, voice, OAuth, and avatar APIs."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import (
    get_current_user_supabase,
    get_session_repository,
    get_message_repository,
    get_agent_service,
    get_voice_service,
    get_oauth_service,
    get_avatar_service,
)


class FakeSessionRepository:
    def __init__(self):
        self.sessions = {
            "session-1": {
                "id": "session-1", "user_id": "user-1", "status": "active", "title": "Chat",
                "created_at": "2026-11-30T12:00:00", "updated_at": "2026-11-30T12:00:00",
                "last_activity_at": "2026-11-30T12:00:00", "vertex_session_id": "vertex-1",
            },
            "ended-1": {
                "id": "ended-1", "user_id": "user-1", "status": "ended", "title": "Ended",
                "created_at": "2026-11-29T12:00:00", "updated_at": "2026-11-29T12:00:00",
                "last_activity_at": "2026-11-29T12:00:00", "vertex_session_id": None,
            },
        }

    async def create_session(self, data):
        row = {"id": "new-session", "status": "active", "title": data.get("title") or "New Chat", "created_at": "2026-11-30T12:00:00", "user_id": "user-1"}
        self.sessions[row["id"]] = row
        return row

    async def get_session_by_id(self, session_id):
        return self.sessions.get(session_id)

    async def get_user_sessions(self, user_id, active_only=True):
        rows = [row for row in self.sessions.values() if row["user_id"] == user_id]
        return [row for row in rows if row["status"] == "active"] if active_only else rows

    async def update_session_title(self, session_id, title):
        self.sessions[session_id]["title"] = title
        self.sessions[session_id]["updated_at"] = "2026-11-30T13:00:00"
        return self.sessions[session_id]

    async def delete_session(self, session_id):
        if session_id not in self.sessions:
            return False
        self.sessions[session_id]["status"] = "deleted"
        return True

    async def end_session(self, session_id):
        self.sessions[session_id]["status"] = "ended"
        self.sessions[session_id]["updated_at"] = "2026-11-30T13:00:00"
        return self.sessions[session_id]

    async def auto_generate_title_from_message(self, session_id, content):
        title = content.strip()[:20] or "New Chat"
        self.sessions[session_id]["title"] = title
        self.sessions[session_id]["updated_at"] = "2026-11-30T13:00:00"
        return self.sessions[session_id]


class FakeMessageRepository:
    def __init__(self):
        self.messages = {"session-1": [{"id": "message-1", "role": "user", "content": "Hello", "message_type": "text", "message_index": 1}]}

    async def count_session_messages(self, session_id):
        return len(self.messages.get(session_id, []))

    async def get_latest_messages(self, session_id, limit=3):
        return self.messages.get(session_id, [])[:limit]

    async def get_session_messages(self, session_id, limit=50):
        return self.messages.get(session_id, [])[:limit]

    async def get_voice_messages(self, session_id):
        return [m for m in self.messages.get(session_id, []) if m["message_type"] == "voice"]

    async def get_first_user_message(self, session_id):
        for message in self.messages.get(session_id, []):
            if message["role"] == "user":
                return message
        return None


class FakeAgentService:
    async def create_agent_session(self, user_id, session_id):
        return {"vertex_integration": True, "agent_session_id": "vertex-1"}


class FakeVoiceService:
    async def process_voice_message(self, **kwargs):
        if kwargs["audio_data"] == b"nospeech":
            return {"success": False, "error": "No speech detected"}
        return {"success": True, "transcription": {"text": "Hello"}, "chat_response": {"text": "Hi"}, "processing_time": {}}

    async def transcribe_audio_only(self, **kwargs):
        return {"success": True, "transcript": "Hello", "confidence": 0.95, "language_code": "en-US", "service": "google_cloud_speech"}

    async def synthesize_text_only(self, **kwargs):
        return {"success": True, "audio_content": "ZmFrZQ==", "audio_format": "mp3", "audio_size": 4, "speaking_rate": 1.0, "service": "google_cloud_tts"}


class FakeOAuthService:
    async def disconnect_service(self, user_id, service):
        return {"success": True, "service": service}

    async def get_service_connection_status(self, user_id):
        return {"gmail": {"connected": True, "email": "gmail@example.com"}, "calendar": {"connected": False, "email": None}}


class FakeAvatarService:
    async def get_user_quota_status(self, user_id):
        return {"can_create_session": True, "total_seconds_used": 60, "remaining_seconds": 840, "quota_exhausted": False, "quota_percentage": 6.67}

    async def can_user_create_session(self, user_id):
        return {"can_create": True, "quota_status": await self.get_user_quota_status(user_id)}

    async def start_session(self, user_id, heygen_session_id, avatar_name="Ann_Therapist_public"):
        return {"success": True, "session_id": "avatar-db-1", "heygen_session_id": heygen_session_id, "status": "active", "quota_status": await self.get_user_quota_status(user_id), "message": "Started"}

    async def end_session(self, heygen_session_id, error_message=None):
        return {"success": True, "session_id": "avatar-db-1", "heygen_session_id": heygen_session_id, "status": "completed", "duration_seconds": 60, "quota_status": await self.get_user_quota_status("user-1")}

    async def get_session_status(self, heygen_session_id):
        return {"exists": True, "active": True, "heygen_session_id": heygen_session_id, "status": "active", "started_at": "2026-11-30T12:00:00", "duration_seconds": 60, "remaining_seconds": 840, "avatar_name": "Ann_Therapist_public"}

    async def get_user_sessions(self, user_id, include_inactive=True):
        return {"sessions": [{"exists": True, "active": True, "heygen_session_id": "heygen-1", "status": "active"}], "total_sessions": 1, "active_sessions": 1, "quota_status": await self.get_user_quota_status(user_id)}

    async def cleanup_orphaned_sessions(self):
        return {"sessions_cleaned": 1, "message": "Cleaned"}


@pytest.fixture
def integration_client():
    session_repo = FakeSessionRepository()
    message_repo = FakeMessageRepository()

    app.dependency_overrides[get_current_user_supabase] = lambda: {"id": "user-1", "email": "test@example.com", "is_active": True}
    app.dependency_overrides[get_session_repository] = lambda: session_repo
    app.dependency_overrides[get_message_repository] = lambda: message_repo
    app.dependency_overrides[get_agent_service] = lambda: FakeAgentService()
    app.dependency_overrides[get_voice_service] = lambda: FakeVoiceService()
    app.dependency_overrides[get_oauth_service] = lambda: FakeOAuthService()
    app.dependency_overrides[get_avatar_service] = lambda: FakeAvatarService()

    with TestClient(app) as client:
        yield client, session_repo, message_repo

    app.dependency_overrides.clear()


@pytest.mark.integration
def test_I_SESS_API_001_create_session(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/sessions/create")
    assert response.status_code == 200
    assert response.json()["status"] == "active"


@pytest.mark.integration
def test_I_SESS_API_002_create_with_title(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/sessions/create", params={"title": "Calendar"})
    assert response.status_code == 200
    assert response.json()["title"] == "Calendar"


@pytest.mark.integration
def test_I_SESS_API_006_create_unauthenticated_contract(integration_client):
    client, _, _ = integration_client
    app.dependency_overrides[get_current_user_supabase] = lambda: (_ for _ in ()).throw(Exception("missing auth"))
    response = client.post("/api/v1/sessions/create")
    assert response.status_code in (401, 500)


@pytest.mark.integration
def test_I_SESS_API_007_list_own_sessions(integration_client):
    client, _, _ = integration_client
    response = client.get("/api/v1/sessions/list")
    assert response.status_code == 200
    assert response.json()["user_id"] == "user-1"


@pytest.mark.integration
def test_I_SESS_API_011_get_own_details(integration_client):
    client, _, _ = integration_client
    response = client.get("/api/v1/sessions/session-1")
    assert response.status_code == 200
    assert response.json()["session_id"] == "session-1"


@pytest.mark.integration
def test_I_SESS_API_012_other_user_session_is_not_found(integration_client):
    client, session_repo, _ = integration_client
    session_repo.sessions["other"] = {"id": "other", "user_id": "user-2", "status": "active", "title": "Other", "created_at": "2026-11-30T12:00:00", "updated_at": "2026-11-30T12:00:00", "last_activity_at": "2026-11-30T12:00:00"}
    response = client.get("/api/v1/sessions/other")
    assert response.status_code == 404


@pytest.mark.integration
def test_I_SESS_API_014_patch_title(integration_client):
    client, _, _ = integration_client
    response = client.patch("/api/v1/sessions/session-1", json={"title": "Gmail"})
    assert response.status_code == 200
    assert response.json()["title"] == "Gmail"


@pytest.mark.integration
def test_I_SESS_API_018_delete_own_session(integration_client):
    client, _, _ = integration_client
    response = client.delete("/api/v1/sessions/session-1")
    assert response.status_code == 200


@pytest.mark.integration
def test_I_SESS_API_021_get_messages(integration_client):
    client, _, _ = integration_client
    response = client.get("/api/v1/sessions/session-1/messages")
    assert response.status_code == 200
    assert response.json()["messages"]


@pytest.mark.integration
def test_I_SESS_API_024_end_active_session(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/sessions/session-1/end")
    assert response.status_code == 200


@pytest.mark.integration
def test_I_VOICE_API_001_complete_voice_success(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/voice/message", data={"session_id": "session-1", "audio_format": "webm", "include_audio_response": "true"}, files={"audio_file": ("voice.webm", b"fake-audio", "audio/webm")})
    assert response.status_code == 200


@pytest.mark.integration
def test_I_VOICE_API_003_non_audio_mime(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/voice/transcribe", data={"audio_format": "webm"}, files={"audio_file": ("bad.txt", b"text", "text/plain")})
    assert response.status_code in (400, 422)


@pytest.mark.integration
def test_I_VOICE_API_011_transcribe_only(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/voice/transcribe", data={"audio_format": "webm"}, files={"audio_file": ("voice.webm", b"fake-audio", "audio/webm")})
    assert response.status_code == 200


@pytest.mark.integration
def test_I_VOICE_API_014_synthesis_success(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/voice/synthesize", json={"text": "Hello", "speaking_rate": 1.0})
    assert response.status_code == 200


@pytest.mark.integration
def test_I_VOICE_API_015_synthesis_empty_text(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/voice/synthesize", json={"text": "", "speaking_rate": 1.0})
    assert response.status_code in (400, 422)


@pytest.mark.integration
def test_I_OAUTH_API_003_unsupported_service(integration_client):
    client, _, _ = integration_client
    response = client.get("/api/v1/oauth/connect/unsupported")
    assert response.status_code == 400


@pytest.mark.integration
def test_I_OAUTH_API_005_disconnect_gmail(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/oauth/disconnect", json={"service": "gmail"})
    assert response.status_code == 200


@pytest.mark.integration
def test_I_OAUTH_API_008_connection_status(integration_client):
    client, _, _ = integration_client
    response = client.get("/api/v1/oauth/status")
    assert response.status_code == 200
    assert "gmail" in response.json()


@pytest.mark.integration
def test_I_AV_API_001_get_quota(integration_client):
    client, _, _ = integration_client
    response = client.get("/api/v1/avatar/quota")
    assert response.status_code == 200


@pytest.mark.integration
def test_I_AV_API_005_start_session(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/avatar/sessions/start", json={"heygen_session_id": "heygen-1", "avatar_name": "Ann_Therapist_public"})
    assert response.status_code == 200


@pytest.mark.integration
def test_I_AV_API_009_end_session(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/avatar/sessions/end", json={"heygen_session_id": "heygen-1"})
    assert response.status_code == 200


@pytest.mark.integration
def test_I_AV_API_013_status(integration_client):
    client, _, _ = integration_client
    response = client.post("/api/v1/avatar/sessions/status", json={"heygen_session_id": "heygen-1"})
    assert response.status_code == 200


@pytest.mark.integration
def test_I_AV_API_021_avatar_health(integration_client):
    client, _, _ = integration_client
    response = client.get("/api/v1/avatar/health")
    assert response.status_code == 200
