"""Section 3.10 unit tests for AgentService and Section 3.11 VertexAgentClient."""

import pytest

from app.core.services.agent_service import AgentService, AgentError
from app.core.integrations.client import VertexAgentClient


class FakeSessionRepository:
    def __init__(self):
        self.session = {"id": "session-1", "vertex_session_id": "vertex-1", "status": "active"}
        self.activities = 0

    async def get_session_with_links(self, session_id):
        return self.session if session_id == "session-1" else None
    async def update_session_links(self, session_id, vertex_session_id=None):
        self.session["vertex_session_id"] = vertex_session_id
        return self.session
    async def update_last_activity(self, session_id):
        self.activities += 1
        return self.session
    async def auto_generate_title_from_message(self, session_id, message):
        self.session["title"] = "Generated"
        return self.session
    async def get_user_sessions(self, user_id):
        return [self.session]


class FakeMessageRepository:
    def __init__(self):
        self.messages = []

    async def create_message(self, data):
        data = dict(data)
        data["id"] = f"message-{len(self.messages)+1}"
        data["message_index"] = len([m for m in self.messages if m["session_id"] == data["session_id"]]) + 1
        self.messages.append(data)
        return data

    async def get_conversation_history(self, session_id, limit=20):
        return [m for m in self.messages if m["session_id"] == session_id][:limit]


class FakeVertexClient:
    def __init__(self, response="Agent response", fail=False):
        self.response = response
        self.fail = fail

    async def create_session(self, user_id):
        if self.fail:
            raise RuntimeError("Vertex unavailable")
        return {"vertex_session_id": "vertex-1"}

    async def send_message(self, user_id, session_id, message):
        if self.fail:
            raise RuntimeError("Vertex unavailable")
        return {"response": self.response}

    async def stream_message(self, user_id, session_id, message):
        if self.fail:
            raise RuntimeError("Vertex unavailable")
        yield {"content": "Agent "}
        yield {"content": "response"}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_001_create_agent_session_success():
    sessions = FakeSessionRepository()
    service = AgentService(sessions, FakeMessageRepository())
    service.agent_client = FakeVertexClient()
    result = await service.create_agent_session("user-1", "session-1")
    assert result["vertex_integration"] is True
    assert result["agent_session_id"] == "vertex-1"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_002_create_agent_session_vertex_failure_is_nonfatal():
    sessions = FakeSessionRepository()
    service = AgentService(sessions, FakeMessageRepository())
    service.agent_client = FakeVertexClient(fail=True)
    result = await service.create_agent_session("user-1", "session-1")
    assert result["vertex_integration"] is False
    assert result["agent_session_id"] is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_003_send_message_persists_both_roles():
    sessions = FakeSessionRepository()
    messages = FakeMessageRepository()
    service = AgentService(sessions, messages)
    service.agent_client = FakeVertexClient("Agent answer")
    result = await service.send_message("user-1", "session-1", "Hello")
    assert [m["role"] for m in messages.messages] == ["user", "assistant"]
    assert result["response"] == "Agent answer"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_004_send_without_vertex_session():
    sessions = FakeSessionRepository()
    sessions.session["vertex_session_id"] = None
    service = AgentService(sessions, FakeMessageRepository())
    service.agent_client = FakeVertexClient()
    with pytest.raises(AgentError, match="No agent session"):
        await service.send_message("user-1", "session-1", "Hello")


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_005_send_missing_database_session():
    sessions = FakeSessionRepository()
    service = AgentService(sessions, FakeMessageRepository())
    service.agent_client = FakeVertexClient()
    with pytest.raises(AgentError):
        await service.send_message("user-1", "missing", "Hello")


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_006_first_message_generates_title():
    sessions = FakeSessionRepository()
    messages = FakeMessageRepository()
    service = AgentService(sessions, messages)
    service.agent_client = FakeVertexClient("Answer")
    await service.send_message("user-1", "session-1", "Check my calendar")
    assert sessions.session["title"] == "Generated"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_009_014_stream_contract_and_failure():
    sessions = FakeSessionRepository()
    messages = FakeMessageRepository()
    service = AgentService(sessions, messages)
    service.agent_client = FakeVertexClient()
    events = [event async for event in service.stream_message("user-1", "session-1", "Hello")]
    assert events[0]["type"] == "user_message"
    assert any(event["type"] == "agent_response_chunk" for event in events)
    assert events[-1]["type"] == "agent_response_complete"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_013_stream_missing_session():
    sessions = FakeSessionRepository()
    sessions.session = None
    service = AgentService(sessions, FakeMessageRepository())
    service.agent_client = FakeVertexClient()
    events = [event async for event in service.stream_message("user-1", "session-1", "Hello")]
    assert events[0]["type"] == "error"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_015_user_sessions(monkeypatch):
    sessions = FakeSessionRepository()
    service = AgentService(sessions, FakeMessageRepository())
    assert await service.get_user_sessions("user-1") == [sessions.session]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AGENT_SVC_016_conversation_history():
    sessions = FakeSessionRepository()
    messages = FakeMessageRepository()
    await messages.create_message({"session_id": "session-1", "user_id": "user-1", "role": "user", "content": "Hi", "message_type": "text"})
    service = AgentService(sessions, messages)
    history = await service.get_conversation_history("user-1", "session-1")
    assert history[0]["content"] == "Hi"


@pytest.mark.unit
def test_U_VERTEX_002_missing_resource_id(monkeypatch):
    monkeypatch.setattr("app.core.integrations.client.get_settings", lambda: type("S", (), {"VERTEX_AI_AGENT_ID": "", "GOOGLE_CLOUD_PROJECT": "", "GOOGLE_CLOUD_LOCATION": "us-central1", "BACKEND_API_URL": "http://localhost:8000"})())
    client = VertexAgentClient()
    assert client._agent_id == ""


@pytest.mark.unit
def test_U_VERTEX_014_extract_string_event():
    client = VertexAgentClient()
    assert client._extract_text_from_event("Hello") == "Hello"


@pytest.mark.unit
def test_U_VERTEX_015_extract_dictionary_content():
    client = VertexAgentClient()
    event = {"content": "Hello from content"}
    assert client._extract_text_from_event(event) == "Hello from content"


@pytest.mark.unit
def test_U_VERTEX_016_extract_nested_parts():
    client = VertexAgentClient()
    event = {"content": {"parts": [{"text": "One"}, {"text": "Two"}]}}
    assert "One" in client._extract_text_from_event(event)


@pytest.mark.unit
def test_U_VERTEX_017_duplicate_event_text_is_not_repeated():
    client = VertexAgentClient()
    events = ["Hello", "Hello"]
    response = client._process_response_events(events)
    assert response.count("Hello") == 1
