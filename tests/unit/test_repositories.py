import pytest

from app.core.database.repositories.session_repository import SessionRepository
from app.core.database.repositories.message_repository import MessageRepository


class FakeResponse:
    def __init__(self, data=None):
        self.data = data


class FakeTable:
    def __init__(self, data=None):
        self.data = data or []

    def insert(self, payload):
        self.payload = payload
        return self

    def select(self, fields):
        return self

    def eq(self, field, value):
        self.field = field
        self.value = value
        return self

    def order(self, field, desc=False):
        return self

    def limit(self, limit):
        return self

    def update(self, payload):
        self.payload = payload
        return self

    def execute(self):
        if hasattr(self, "payload"):
            payload = dict(self.payload)
            payload.setdefault("id", "generated-id")
            return FakeResponse([payload])
        return FakeResponse([])


class FakeDB:
    def __init__(self):
        self.tables = {}

    def table(self, name):
        return self.tables.setdefault(name, FakeTable())


@pytest.mark.unit
@pytest.mark.asyncio
async def test_session_repository_create():
    repo = SessionRepository(FakeDB())
    session = await repo.create_session({"user_id": "user-1", "title": "Test"})
    assert session["id"] == "generated-id"
    assert session["status"] == "active"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_session_repository_missing_session():
    repo = SessionRepository(FakeDB())
    assert await repo.get_session_by_id("missing") is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_message_repository_create_text():
    repo = MessageRepository(FakeDB())
    message = await repo.create_message({"session_id": "session-1", "user_id": "user-1", "role": "user", "content": "Hello"})
    assert message["role"] == "user"
    assert message["message_type"] == "text"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_message_repository_rejects_invalid_role():
    repo = MessageRepository(FakeDB())
    with pytest.raises(ValueError, match="Invalid role"):
        await repo.create_message({"session_id": "session-1", "user_id": "user-1", "role": "system", "content": "Hello"})


@pytest.mark.unit
def test_session_title_generation_empty():
    repo = SessionRepository(FakeDB())
    assert repo._generate_title_from_content("  ") == "New Chat"


@pytest.mark.unit
def test_session_title_generation_truncates():
    repo = SessionRepository(FakeDB())
    title = repo._generate_title_from_content("Please summarize all of my recent unread email messages")
    assert 1 <= len(title) <= 20
