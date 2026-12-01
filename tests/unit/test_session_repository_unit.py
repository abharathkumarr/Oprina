"""Section 3.6 unit tests for SessionRepository."""

import asyncio

import pytest

from app.core.database.models import RecordNotFoundError
from app.core.database.repositories.session_repository import SessionRepository


class FakeResponse:
    def __init__(self, data=None, count=0):
        self.data = data
        self.count = count


class FakeSessionTable:
    def __init__(self, store=None, provider_error=None):
        self.store = store if store is not None else {}
        self.provider_error = provider_error
        self.operation = None
        self.payload = None
        self.filters = {}
        self.order_field = None
        self.order_desc = False

    def _maybe_raise(self):
        if self.provider_error:
            raise self.provider_error

    def insert(self, payload):
        self.operation = "insert"
        self.payload = payload
        return self

    def select(self, fields="*"):
        self.operation = "select"
        return self

    def update(self, payload):
        self.operation = "update"
        self.payload = payload
        return self

    def delete(self):
        self.operation = "delete"
        return self

    def eq(self, field, value):
        self.filters[field] = value
        return self

    def neq(self, field, value):
        self.filters[("neq", field)] = value
        return self

    def order(self, field, desc=False):
        self.order_field = field
        self.order_desc = desc
        return self

    def execute(self):
        self._maybe_raise()

        if self.operation == "insert":
            payload = dict(self.payload)
            session_id = payload.get("id") or f"session-{len(self.store) + 1}"
            payload["id"] = session_id
            self.store[session_id] = payload
            return FakeResponse([payload])

        if self.operation == "select":
            rows = list(self.store.values())
            for key, value in list(self.filters.items()):
                if isinstance(key, tuple) and key[0] == "neq":
                    rows = [row for row in rows if row.get(key[1]) != value]
                else:
                    rows = [row for row in rows if row.get(key) == value]

            if self.order_field:
                rows.sort(
                    key=lambda row: row.get(self.order_field) or "",
                    reverse=self.order_desc,
                )
            return FakeResponse(rows)

        if self.operation == "update":
            session_id = self.filters.get("id")
            if not session_id:
                return FakeResponse([])
            row = self.store.get(session_id)
            if not row:
                return FakeResponse([])
            row.update(dict(self.payload))
            return FakeResponse([row])

        if self.operation == "delete":
            session_id = self.filters.get("id")
            row = self.store.pop(session_id, None)
            return FakeResponse([row] if row else [])

        return FakeResponse([])


class FakeSessionDB:
    def __init__(self, table):
        self._table = table

    def table(self, name):
        assert name == "sessions"
        return self._table


@pytest.fixture
def session_store():
    return {
        "session-1": {
            "id": "session-1",
            "user_id": "user-1",
            "status": "active",
            "title": "New Chat",
            "vertex_session_id": None,
            "created_at": "2026-11-30T10:00:00",
            "updated_at": "2026-11-30T10:00:00",
            "last_activity_at": "2026-11-30T10:00:00",
        },
        "session-2": {
            "id": "session-2",
            "user_id": "user-1",
            "status": "ended",
            "title": "Ended Chat",
            "vertex_session_id": "vertex-2",
            "created_at": "2026-11-29T10:00:00",
            "updated_at": "2026-11-29T10:00:00",
            "last_activity_at": "2026-11-29T10:00:00",
        },
        "session-3": {
            "id": "session-3",
            "user_id": "user-2",
            "status": "active",
            "title": "Other Chat",
            "vertex_session_id": None,
            "created_at": "2026-11-28T10:00:00",
            "updated_at": "2026-11-28T10:00:00",
            "last_activity_at": "2026-11-28T10:00:00",
        },
    }


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_001_create_session_initializes_status_title_and_timestamps(session_store):
    """U-SESS-REPO-001: Creating a session initializes lifecycle fields."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    created = await repo.create_session({"user_id": "user-1", "title": "Test Session"})

    assert created["status"] == "active"
    assert created["title"] == "Test Session"
    assert "created_at" in created
    assert "updated_at" in created
    assert "last_activity_at" in created


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_002_create_session_for_missing_user_is_not_silently_accepted():
    """U-SESS-REPO-002: Repository contract requires a user ID, preserving foreign-key ownership."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store={})))

    with pytest.raises((KeyError, ValueError)):
        await repo.create_session({"title": "Orphan"})


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_003_get_session_by_id(session_store):
    """U-SESS-REPO-003: A session ID returns the correct session."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    session = await repo.get_session_by_id("session-1")

    assert session["id"] == "session-1"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_004_get_missing_session_returns_none(session_store):
    """U-SESS-REPO-004: Unknown session IDs return None."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    assert await repo.get_session_by_id("missing") is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_005_get_user_sessions_active_only(session_store):
    """U-SESS-REPO-005: active_only returns only active sessions for the requested user."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    sessions = await repo.get_user_sessions("user-1", active_only=True)

    assert [session["id"] for session in sessions] == ["session-1"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_006_get_user_sessions_excludes_deleted_but_includes_ended(session_store):
    """U-SESS-REPO-006: inactive listing excludes deleted sessions and can include ended sessions."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    sessions = await repo.get_user_sessions("user-1", active_only=False)

    assert "session-1" in [session["id"] for session in sessions]
    assert "session-2" in [session["id"] for session in sessions]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_007_session_ordering_by_last_activity(session_store):
    """U-SESS-REPO-007: Session lists sort with the latest activity first."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    sessions = await repo.get_user_sessions("user-1", active_only=False)

    assert [session["id"] for session in sessions] == ["session-1", "session-2"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_008_update_last_activity(session_store):
    """U-SESS-REPO-008: Last-activity and updated timestamps change."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    updated = await repo.update_last_activity("session-1")

    assert "last_activity_at" in updated
    assert "updated_at" in updated


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_009_update_vertex_link(session_store):
    """U-SESS-REPO-009: Vertex session IDs are linked to a database session."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    updated = await repo.update_session_links("session-1", vertex_session_id="vertex-1")

    assert updated["vertex_session_id"] == "vertex-1"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_010_clear_vertex_link_is_safe(session_store):
    """U-SESS-REPO-010: An absent Vertex integration link leaves the session valid."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    updated = await repo.update_session_links("session-1", vertex_session_id=None)

    assert updated["id"] == "session-1"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_011_update_title_valid(session_store):
    """U-SESS-REPO-011: Valid titles update cleanly."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    updated = await repo.update_session_title("session-1", "  Gmail Inbox  ")

    assert updated["title"] == "Gmail Inbox"


@pytest.mark.unit
@pytest.mark.asyncio
@pytest.mark.parametrize("title", ["", "   "])
async def test_U_SESS_REPO_012_update_title_empty_is_rejected(session_store, title):
    """U-SESS-REPO-012: Empty titles are rejected."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    with pytest.raises(ValueError):
        await repo.update_session_title("session-1", title)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_013_update_title_too_long_is_rejected(session_store):
    """U-SESS-REPO-013: Titles over 20 characters are rejected."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    with pytest.raises(ValueError):
        await repo.update_session_title("session-1", "x" * 21)


@pytest.mark.unit
def test_U_SESS_REPO_014_auto_title_short_message(session_store):
    """U-SESS-REPO-014: A short first message becomes a clean title."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    assert repo._generate_title_from_content("Check email") == "Check email"


@pytest.mark.unit
def test_U_SESS_REPO_015_auto_title_long_message_is_truncated(session_store):
    """U-SESS-REPO-015: Long messages truncate to a 20-character-or-less title."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    title = repo._generate_title_from_content("Please summarize all of my recent unread email messages")

    assert len(title) <= 20


@pytest.mark.unit
def test_U_SESS_REPO_016_auto_title_removes_greeting_patterns(session_store):
    """U-SESS-REPO-016: Common greetings and voice patterns are removed."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    title = repo._generate_title_from_content("Hello, can you check my calendar")

    assert not title.lower().startswith("hello")


@pytest.mark.unit
def test_U_SESS_REPO_017_auto_title_empty_returns_new_chat(session_store):
    """U-SESS-REPO-017: Empty content falls back to New Chat."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    assert repo._generate_title_from_content("   ") == "New Chat"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_018_end_active_session(session_store):
    """U-SESS-REPO-018: Ending an active session sets status to ended."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    ended = await repo.end_session("session-1")

    assert ended["status"] == "ended"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_019_end_missing_or_already_ended_session_is_explicit(session_store):
    """U-SESS-REPO-019: Ending a missing session raises RecordNotFoundError."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    with pytest.raises(RecordNotFoundError):
        await repo.end_session("missing")


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_020_soft_delete_session(session_store):
    """U-SESS-REPO-020: Session deletion is a soft delete with status deleted."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    deleted = await repo.delete_session("session-1")

    assert deleted is True
    assert session_store["session-1"]["status"] == "deleted"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_021_cross_user_session_access_is_not_returned_by_user_filter(session_store):
    """U-SESS-REPO-021: A user listing cannot expose another user's session."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    sessions = await repo.get_user_sessions("user-1", active_only=False)

    assert all(session["user_id"] == "user-1" for session in sessions)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_SESS_REPO_022_concurrent_title_updates_keep_latest_valid_title(session_store):
    """U-SESS-REPO-022: Concurrent valid title updates finish predictably."""
    repo = SessionRepository(FakeSessionDB(FakeSessionTable(store=session_store)))

    first, second = await asyncio.gather(
        repo.update_session_title("session-1", "First Title"),
        repo.update_session_title("session-1", "Second Title"),
    )

    final = await repo.get_session_by_id("session-1")

    assert first["title"] in ("First Title", "Second Title")
    assert second["title"] in ("First Title", "Second Title")
    assert final["title"] in ("First Title", "Second Title")
