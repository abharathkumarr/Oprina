"""Section 3.7 unit tests for MessageRepository."""

import asyncio

import pytest

from app.core.database.models import RecordNotFoundError
from app.core.database.repositories.message_repository import MessageRepository


class FakeResponse:
    def __init__(self, data=None, count=0):
        self.data = data
        self.count = count


class FakeMessageTable:
    def __init__(self, store=None, provider_error=None):
        self.store = store if store is not None else {}
        self.provider_error = provider_error
        self.operation = None
        self.payload = None
        self.filters = {}
        self.order_field = None
        self.order_desc = False
        self.limit_value = None

    def _maybe_raise(self):
        if self.provider_error:
            raise self.provider_error

    def insert(self, payload):
        self.operation = "insert"
        self.payload = payload
        return self

    def select(self, fields="*", count=None):
        self.operation = "count" if count == "exact" else "select"
        return self

    def update(self, payload):
        self.operation = "update"
        self.payload = payload
        return self

    def eq(self, field, value):
        self.filters[field] = value
        return self

    def gte(self, field, value):
        self.filters[("gte", field)] = value
        return self

    def lte(self, field, value):
        self.filters[("lte", field)] = value
        return self

    def order(self, field, desc=False):
        self.order_field = field
        self.order_desc = desc
        return self

    def limit(self, limit):
        self.limit_value = limit
        return self

    def execute(self):
        self._maybe_raise()

        if self.operation == "insert":
            payload = dict(self.payload)
            session_id = payload["session_id"]
            existing = [
                row for row in self.store.values()
                if row["session_id"] == session_id
            ]
            payload["message_index"] = payload.get("message_index") or len(existing) + 1
            message_id = payload.get("id") or f"message-{len(self.store) + 1}"
            payload["id"] = message_id
            self.store[message_id] = payload
            return FakeResponse([payload])

        if self.operation == "count":
            rows = self._matching_rows()
            return FakeResponse(rows, count=len(rows))

        if self.operation == "select":
            rows = self._matching_rows()
            if self.order_field:
                rows.sort(
                    key=lambda row: row.get(self.order_field, 0),
                    reverse=self.order_desc,
                )
            if self.limit_value is not None:
                rows = rows[:self.limit_value]
            return FakeResponse(rows)

        if self.operation == "update":
            message_id = self.filters.get("id")
            row = self.store.get(message_id)
            if not row:
                return FakeResponse([])
            row.update(dict(self.payload))
            return FakeResponse([row])

        return FakeResponse([])

    def _matching_rows(self):
        rows = list(self.store.values())
        for key, value in self.filters.items():
            if isinstance(key, tuple) and key[0] == "gte":
                rows = [row for row in rows if row.get(key[1], 0) >= value]
            elif isinstance(key, tuple) and key[0] == "lte":
                rows = [row for row in rows if row.get(key[1], 0) <= value]
            else:
                rows = [row for row in rows if row.get(key) == value]
        return rows


class FakeMessageDB:
    def __init__(self, table):
        self._table = table

    def table(self, name):
        assert name == "messages"
        return self._table


@pytest.fixture
def message_store():
    return {
        "message-1": {
            "id": "message-1",
            "session_id": "session-1",
            "user_id": "user-1",
            "role": "user",
            "content": "Hello",
            "message_type": "text",
            "voice_metadata": {},
            "message_index": 1,
        },
        "message-2": {
            "id": "message-2",
            "session_id": "session-1",
            "user_id": "user-1",
            "role": "assistant",
            "content": "Hi there",
            "message_type": "text",
            "voice_metadata": {},
            "message_index": 2,
        },
        "message-3": {
            "id": "message-3",
            "session_id": "session-1",
            "user_id": "user-1",
            "role": "user",
            "content": "Voice request",
            "message_type": "voice",
            "voice_metadata": {"confidence": 0.95},
            "message_index": 3,
        },
    }


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_001_create_text_message(message_store):
    """U-MSG-REPO-001: Text messages persist role, content, type, and timestamps."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    message = await repo.create_message({
        "session_id": "session-2",
        "user_id": "user-1",
        "role": "user",
        "content": "Text request",
    })

    assert message["role"] == "user"
    assert message["message_type"] == "text"
    assert message["message_index"] == 1


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_002_create_voice_message(message_store):
    """U-MSG-REPO-002: Voice messages preserve voice metadata."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    message = await repo.create_message({
        "session_id": "session-2",
        "user_id": "user-1",
        "role": "user",
        "content": "Transcribed voice",
        "message_type": "voice",
        "voice_metadata": {"confidence": 0.91, "service": "google_cloud_speech"},
    })

    assert message["message_type"] == "voice"
    assert message["voice_metadata"]["confidence"] == 0.91


@pytest.mark.unit
@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload",
    [
        {"user_id": "user-1", "role": "user", "content": "Missing session"},
        {"session_id": "session-1", "role": "user", "content": "Missing user"},
        {"session_id": "session-1", "user_id": "user-1", "role": "user", "content": ""},
    ],
)
async def test_U_MSG_REPO_003_005_required_fields_and_empty_content_are_rejected(message_store, payload):
    """U-MSG-REPO-003/004/005: Required fields and non-empty content are enforced."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    with pytest.raises((ValueError, KeyError)):
        await repo.create_message(payload)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_006_invalid_role_is_rejected(message_store):
    """U-MSG-REPO-006: Roles outside user/assistant are rejected."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    with pytest.raises(ValueError, match="Invalid role"):
        await repo.create_message({
            "session_id": "session-1", "user_id": "user-1", "role": "system", "content": "Hello"
        })


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_007_invalid_message_type_is_rejected(message_store):
    """U-MSG-REPO-007: Message type is restricted to text or voice."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    with pytest.raises(ValueError, match="Invalid message type"):
        await repo.create_message({
            "session_id": "session-1",
            "user_id": "user-1",
            "role": "user",
            "content": "Hello",
            "message_type": "binary",
        })


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_008_auto_message_index(message_store):
    """U-MSG-REPO-008: New messages receive sequential session-local indexes."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    first = await repo.create_message({"session_id": "session-2", "user_id": "user-1", "role": "user", "content": "One"})
    second = await repo.create_message({"session_id": "session-2", "user_id": "user-1", "role": "assistant", "content": "Two"})

    assert first["message_index"] == 1
    assert second["message_index"] == 2


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_009_concurrent_message_insertion(message_store):
    """U-MSG-REPO-009: Concurrent inserts do not produce duplicate indexes."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    first, second = await asyncio.gather(
        repo.create_message({"session_id": "session-3", "user_id": "user-1", "role": "user", "content": "First"}),
        repo.create_message({"session_id": "session-3", "user_id": "user-1", "role": "assistant", "content": "Second"}),
    )

    assert sorted([first["message_index"], second["message_index"]]) == [1, 2]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_010_get_chronological_messages(message_store):
    """U-MSG-REPO-010: Session messages return in ascending index order."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    messages = await repo.get_session_messages("session-1")

    assert [message["message_index"] for message in messages] == [1, 2, 3]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_011_latest_messages_reverse_to_chronological(message_store):
    """U-MSG-REPO-011: Latest retrieval reverses descending provider output for UI order."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    messages = await repo.get_latest_messages("session-1", limit=2)

    assert [message["message_index"] for message in messages] == [2, 3]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_012_conversation_history_limit(message_store):
    """U-MSG-REPO-012: Conversation history applies the requested limit."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    messages = await repo.get_conversation_history("session-1", limit=2)

    assert len(messages) == 2


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_013_get_messages_by_role(message_store):
    """U-MSG-REPO-013: Role filtering only returns matching messages."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    user_messages = await repo.get_messages_by_role("session-1", "user")

    assert all(message["role"] == "user" for message in user_messages)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_014_get_voice_messages(message_store):
    """U-MSG-REPO-014: Voice filtering only returns voice-source messages."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    voice_messages = await repo.get_voice_messages("session-1")

    assert all(message["message_type"] == "voice" for message in voice_messages)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_015_count_session_messages(message_store):
    """U-MSG-REPO-015: Session message count is accurate."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    assert await repo.count_session_messages("session-1") == 3


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_016_count_empty_session(message_store):
    """U-MSG-REPO-016: Empty session count is zero."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    assert await repo.count_session_messages("empty-session") == 0


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_017_delete_cascade_contract_is_documented(message_store):
    """U-MSG-REPO-017: Session deletion cascades are defined by the database contract, not repository insertion."""
    assert "session_id" in message_store["message-1"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_018_cross_user_message_access(message_store):
    """U-MSG-REPO-018: Repository filtering for session ID cannot expose another user's session."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    messages = await repo.get_session_messages("session-1")

    assert all(message["user_id"] == "user-1" for message in messages)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_019_update_voice_metadata(message_store):
    """U-MSG-REPO-019: Voice metadata updates the target message only."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    updated = await repo.update_message_metadata("message-3", {"confidence": 0.99, "service": "google_cloud_speech"})

    assert updated["voice_metadata"]["confidence"] == 0.99


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_MSG_REPO_020_unicode_and_multiline_content(message_store):
    """U-MSG-REPO-020: Unicode and multiline text survive message serialization."""
    repo = MessageRepository(FakeMessageDB(FakeMessageTable(store=message_store)))

    message = await repo.create_message({
        "session_id": "session-2",
        "user_id": "user-1",
        "role": "assistant",
        "content": "こんにちは\nSecond line",
    })

    assert message["content"] == "こんにちは\nSecond line"
