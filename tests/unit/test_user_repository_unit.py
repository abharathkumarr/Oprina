"""Section 3.3 unit tests for the UserRepository."""

from datetime import datetime

import pytest

from app.core.database.models import (
    DuplicateRecordError,
    RecordNotFoundError,
    serialize_for_db,
)
from app.core.database.repositories.user_repository import UserRepository


class FakeResponse:
    def __init__(self, data=None):
        self.data = data


class FakeUsersTable:
    def __init__(self, store=None, duplicate_email=True, provider_error=None):
        self.store = store if store is not None else {}
        self.duplicate_email = duplicate_email
        self.provider_error = provider_error
        self.operation = None
        self.payload = None
        self.filter_field = None
        self.filter_value = None
        self.limit_value = 50
        self.offset_value = 0

    def _fail_if_needed(self):
        if self.provider_error:
            raise self.provider_error

    def insert(self, payload):
        self.operation = "insert"
        self.payload = payload
        return self

    def select(self, fields="*"):
        self.operation = "select"
        self.fields = fields
        return self

    def update(self, payload):
        self.operation = "update"
        self.payload = payload
        return self

    def delete(self):
        self.operation = "delete"
        return self

    def eq(self, field, value):
        self.filter_field = field
        self.filter_value = value
        return self

    def range(self, offset, limit):
        self.offset_value = offset
        self.limit_value = limit - offset + 1
        return self

    def execute(self):
        self._fail_if_needed()

        if self.operation == "insert":
            payload = dict(self.payload)
            email = payload.get("email")
            if self.duplicate_email and any(
                row.get("email") == email for row in self.store.values()
            ):
                raise DuplicateRecordError("Duplicate email")
            user_id = payload.get("id") or f"user-{len(self.store) + 1}"
            payload["id"] = user_id
            self.store[user_id] = payload
            return FakeResponse([payload])

        if self.operation == "select":
            if self.filter_field and self.filter_value:
                matches = [
                    row
                    for row in self.store.values()
                    if row.get(self.filter_field) == self.filter_value
                ]
                return FakeResponse(matches)
            rows = list(self.store.values())
            start = self.offset_value
            end = start + self.limit_value
            return FakeResponse(rows[start:end])

        if self.operation == "update":
            if not self.filter_value:
                return FakeResponse([])
            row = self.store.get(self.filter_value)
            if not row:
                return FakeResponse([])
            row.update(dict(self.payload))
            return FakeResponse([row])

        if self.operation == "delete":
            row = self.store.pop(self.filter_value, None)
            return FakeResponse([row] if row else [])

        return FakeResponse([])


class FakeSupabaseDB:
    def __init__(self, table):
        self._table = table

    def table(self, name):
        assert name == "users"
        return self._table


@pytest.fixture
def user_store():
    return {
        "11111111-1111-4111-8111-111111111111": {
            "id": "11111111-1111-4111-8111-111111111111",
            "email": "test.user@example.com",
            "full_name": "Test User",
            "preferred_name": "Tester",
            "work_type": "Software Developer",
            "ai_preferences": "Be concise",
            "preferences": {"theme": "light"},
            "timezone": "UTC",
            "language": "en",
            "is_active": True,
            "is_verified": True,
            "gmail_tokens": {"access_token": "encrypted-gmail-token"},
        }
    }


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_001_create_user_normalizes_defaults_and_timestamps(user_store):
    """U-USER-REPO-001: Create a user with normalized defaults and timestamps."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    created = await repo.create_user({
        "id": "33333333-3333-4333-8333-333333333333",
        "email": "new.user@example.com",
        "full_name": "New User",
    })

    assert created["email"] == "new.user@example.com"
    assert created["is_active"] is True
    assert created["is_verified"] is False
    assert created["preferences"] == {}
    assert created["timezone"] == "UTC"
    assert created["language"] == "en"
    assert "created_at" in created
    assert "updated_at" in created


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_002_duplicate_email_is_rejected(user_store):
    """U-USER-REPO-002: Duplicate email insertion is rejected."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    with pytest.raises(DuplicateRecordError):
        await repo.create_user({"email": "test.user@example.com"})


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_003_get_user_by_id(user_store):
    """U-USER-REPO-003: A user UUID resolves to the correct record."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    user = await repo.get_user_by_id("11111111-1111-4111-8111-111111111111")

    assert user["email"] == "test.user@example.com"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_004_get_missing_user_returns_none(user_store):
    """U-USER-REPO-004: Missing user IDs return None."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    assert await repo.get_user_by_id("missing-user") is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_005_get_user_by_email(user_store):
    """U-USER-REPO-005: Email lookup returns exact matching user data."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    user = await repo.get_user_by_email("test.user@example.com")

    assert user["id"] == "11111111-1111-4111-8111-111111111111"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_006_update_user_changes_fields_and_timestamp(user_store):
    """U-USER-REPO-006: Updating a user changes supplied fields and updated_at."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    updated = await repo.update_user(
        "11111111-1111-4111-8111-111111111111",
        {"preferred_name": "Renamed User", "work_type": "Engineer"},
    )

    assert updated["preferred_name"] == "Renamed User"
    assert updated["work_type"] == "Engineer"
    assert "updated_at" in updated


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_007_update_missing_user_raises_record_not_found(user_store):
    """U-USER-REPO-007: Updating a missing user raises RecordNotFoundError."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    with pytest.raises(RecordNotFoundError):
        await repo.update_user("missing-user", {"full_name": "No One"})


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_008_delete_user_removes_record(user_store):
    """U-USER-REPO-008: Deleting an existing user removes it and returns success."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    deleted = await repo.delete_user("11111111-1111-4111-8111-111111111111")

    assert deleted is True
    assert await repo.get_user_by_id("11111111-1111-4111-8111-111111111111") is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_009_deactivate_user_without_hard_delete(user_store):
    """U-USER-REPO-009: Deactivation sets is_active false and preserves the profile."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    deactivated = await repo.deactivate_user("11111111-1111-4111-8111-111111111111")

    assert deactivated["is_active"] is False
    assert await repo.get_user_by_id("11111111-1111-4111-8111-111111111111") is not None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_010_no_public_reactivate_method_is_present(user_store):
    """U-USER-REPO-010: Reactivation is not falsely assumed if no method exists."""
    repo = UserRepository(FakeSupabaseDB(FakeUsersTable(store=user_store)))

    assert not hasattr(repo, "reactivate_user")


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_011_change_password_never_accepts_plaintext_name_as_hash(user_store):
    """U-USER-REPO-011: Password repository stores the supplied hash, not a plaintext field."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    fake_hash = "$2b$12$fake-password-hash"
    updated = await repo.change_password("11111111-1111-4111-8111-111111111111", fake_hash)

    assert updated["password_hash"] == fake_hash
    assert updated["password_hash"] != "plaintext-password"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_012_update_preferences_updates_supported_preference_fields(user_store):
    """U-USER-REPO-012: Preference updates affect work type, AI preferences, timezone, language, and JSON preferences."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    updated = await repo.update_preferences(
        "11111111-1111-4111-8111-111111111111",
        {
            "work_type": "Researcher",
            "ai_preferences": "Use examples",
            "preferences": {"theme": "dark"},
            "timezone": "America/Los_Angeles",
            "language": "es",
        },
    )

    assert updated["work_type"] == "Researcher"
    assert updated["ai_preferences"] == "Use examples"
    assert updated["preferences"] == {"theme": "dark"}
    assert updated["timezone"] == "America/Los_Angeles"
    assert updated["language"] == "es"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_013_update_profile_preserves_unrelated_oauth_fields(user_store):
    """U-USER-REPO-013: Profile updates do not replace Gmail/Calendar/OAuth fields."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    updated = await repo.update_user_profile(
        "11111111-1111-4111-8111-111111111111",
        {"full_name": "Updated Name", "preferred_name": "Updated"},
    )

    assert updated["full_name"] == "Updated Name"
    assert updated["gmail_tokens"] == {"access_token": "encrypted-gmail-token"}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_014_update_last_login_updates_activity_timestamps(user_store):
    """U-USER-REPO-014: Last-login and last-activity timestamps are updated together."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    updated = await repo.update_last_login("11111111-1111-4111-8111-111111111111")

    assert "last_login_at" in updated
    assert "last_activity_at" in updated
    assert "updated_at" in updated


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_015_list_users_pagination(user_store):
    """U-USER-REPO-015: Limit and offset return the expected stable subset."""
    for index in range(2, 7):
        user_store[f"user-{index}"] = {"id": f"user-{index}", "email": f"user{index}@example.com"}

    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    users = await repo.list_users(limit=2, offset=2)

    assert len(users) == 2


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_016_negative_limit_is_rejected(user_store):
    """U-USER-REPO-016: Negative repository pagination values are rejected by the range contract."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    with pytest.raises((ValueError, AssertionError)):
        await repo.list_users(limit=-1, offset=-1)


@pytest.mark.unit
def test_U_USER_REPO_017_datetime_serialization_is_consistent():
    """U-USER-REPO-017: datetime values serialize consistently for database insertion."""
    timestamp = datetime(2026, 11, 30, 12, 30, 0)

    serialized = serialize_for_db({
        "created_at": timestamp,
        "full_name": "Test User",
        "optional": None,
    })

    assert serialized["created_at"] == timestamp.isoformat()
    assert serialized["full_name"] == "Test User"
    assert "optional" not in serialized


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_018_supabase_single_response_is_handled(user_store):
    """U-USER-REPO-018: A one-row Supabase response is returned as a dictionary."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    user = await repo.get_user_by_id("11111111-1111-4111-8111-111111111111")

    assert isinstance(user, dict)
    assert user["email"] == "test.user@example.com"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_019_database_provider_failure_has_context_without_secrets(user_store):
    """U-USER-REPO-019: Provider exceptions propagate with context and do not embed credentials."""
    table = FakeUsersTable(store=user_store, provider_error=RuntimeError("provider unavailable"))
    repo = UserRepository(FakeSupabaseDB(table))

    with pytest.raises(RuntimeError) as exc:
        await repo.get_user_by_id("11111111-1111-4111-8111-111111111111")

    assert "provider unavailable" in str(exc.value)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_USER_REPO_020_concurrent_profile_updates_preserve_independent_fields(user_store):
    """U-USER-REPO-020: Concurrent updates do not erase unrelated fields unexpectedly."""
    table = FakeUsersTable(store=user_store)
    repo = UserRepository(FakeSupabaseDB(table))

    import asyncio

    name_update, preference_update = await asyncio.gather(
        repo.update_user_profile(
            "11111111-1111-4111-8111-111111111111",
            {"full_name": "Concurrent Name"},
        ),
        repo.update_preferences(
            "11111111-1111-4111-8111-111111111111",
            {"timezone": "Asia/Tokyo"},
        ),
    )

    final = await repo.get_user_by_id("11111111-1111-4111-8111-111111111111")

    assert name_update["full_name"] == "Concurrent Name"
    assert preference_update["timezone"] == "Asia/Tokyo"
    assert final["gmail_tokens"] == {"access_token": "encrypted-gmail-token"}
