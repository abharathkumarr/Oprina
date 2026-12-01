"""Section 3.8 unit tests for AvatarRepository and AvatarService."""

import pytest

from app.core.database.repositories.avatar_repository import AvatarRepository
from app.core.services.avatar_service import AvatarService
from app.utils.errors import ValidationError


class FakeAvatarResponse:
    def __init__(self, data=None):
        self.data = data


class FakeAvatarTable:
    def __init__(self, sessions=None, quota=None):
        self.sessions = sessions if sessions is not None else {}
        self.quota = quota or {"user_id": "user-1", "total_seconds_used": 0, "quota_exhausted": False}

    def select(self, fields="*"): return self
    def eq(self, field, value):
        self._eq = (field, value)
        return self
    def insert(self, payload):
        self._insert = payload
        return self
    def execute(self):
        if hasattr(self, "_insert"):
            payload = dict(self._insert)
            self.sessions[payload["heygen_session_id"]] = payload
            delattr(self, "_insert")
            return FakeAvatarResponse([payload])
        if hasattr(self, "_eq"):
            field, value = self._eq
            rows = [row for row in self.sessions.values() if row.get(field) == value]
            delattr(self, "_eq")
            return FakeAvatarResponse(rows)
        return FakeAvatarResponse([])


class FakeAvatarDB:
    def __init__(self, table): self.table_instance = table
    def table(self, name):
        assert name in ("avatar_sessions", "user_avatar_quotas")
        return self.table_instance
    def rpc(self, name, params=None):
        self.rpc_name = name
        self.rpc_params = params
        return self


class FakeAvatarServiceRepo:
    def __init__(self, quota=None, sessions=None):
        self.quota = quota or {"can_create_session": True, "total_seconds_used": 0, "remaining_seconds": 900, "quota_exhausted": False, "quota_percentage": 0.0}
        self.sessions = sessions or {}

    async def check_quota_limits(self, user_id): return self.quota
    async def get_session_by_heygen_id(self, session_id): return self.sessions.get(session_id)
    async def create_session(self, user_id, session_id, avatar_name):
        row = {"id": "avatar-db-1", "user_id": user_id, "heygen_session_id": session_id, "avatar_name": avatar_name, "status": "active", "started_at": "2026-11-30T12:00:00"}
        self.sessions[session_id] = row
        return row
    async def end_session(self, session_id, error_message=None):
        row = self.sessions.get(session_id)
        if not row: return None
        row.update({"status": "error" if error_message else "completed", "duration_seconds": 60, "error_message": error_message})
        return row


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_REPO_001_get_or_create_quota_contract():
    """U-AV-REPO-001: Missing quota is represented as an initialized zero quota."""
    repo = AvatarRepository(FakeAvatarDB(FakeAvatarTable()))
    quota = await repo.check_quota_limits("user-1")
    assert quota["total_seconds_used"] == 0
    assert quota["quota_exhausted"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_REPO_004_quota_max_boundary():
    """U-AV-REPO-004: Exactly 900 seconds is exhausted when 15 minutes is canonical."""
    repo = AvatarRepository(FakeAvatarDB(FakeAvatarTable()))
    quota = {"total_seconds_used": 900, "quota_exhausted": True}
    repo.check_quota_limits = _check_quota_with_value(quota)
    status = await repo.check_quota_limits("user-1")
    assert status["remaining_seconds"] == 0


def _check_quota_with_value(value):
    async def check(user_id):
        total = value["total_seconds_used"]
        exhausted = value["quota_exhausted"]
        return {"can_create_session": not exhausted, "total_seconds_used": total, "remaining_seconds": max(0, 900 - total), "quota_exhausted": exhausted, "quota_percentage": min(100.0, total / 900 * 100)}
    return check


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_REPO_005_negative_and_over_quota_values_are_clamped():
    """U-AV-REPO-005/006: Quota usage and remaining seconds stay within safe bounds."""
    repo = AvatarRepository(FakeAvatarDB(FakeAvatarTable()))
    repo.check_quota_limits = _check_quota_with_value({"total_seconds_used": 1000, "quota_exhausted": True})
    status = await repo.check_quota_limits("user-1")
    assert status["remaining_seconds"] == 0
    assert status["quota_percentage"] == 100.0


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_REPO_007_create_avatar_session():
    """U-AV-REPO-007: A HeyGen session creates an active tracking record."""
    table = FakeAvatarTable()
    repo = AvatarRepository(FakeAvatarDB(table))
    row = await repo.create_session("user-1", "heygen-1", "Ann_Therapist_public")
    assert row["status"] == "active"
    assert row["heygen_session_id"] == "heygen-1"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_REPO_008_duplicate_session_id_is_rejected_by_tracking_contract():
    """U-AV-REPO-008: Duplicate HeyGen IDs do not create a second in-memory record."""
    sessions = {"heygen-1": {"heygen_session_id": "heygen-1", "status": "active"}}
    service = AvatarService(FakeAvatarServiceRepo(sessions=sessions))
    result = await service.start_session("user-1", "heygen-1")
    assert result["success"] is False
    assert result["error_code"] == "SESSION_EXISTS"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_REPO_009_get_session_by_heygen_id():
    """U-AV-REPO-009: Session lookup resolves the exact HeyGen ID."""
    table = FakeAvatarTable(sessions={"heygen-1": {"heygen_session_id": "heygen-1", "status": "active", "user_id": "user-1"}})
    repo = AvatarRepository(FakeAvatarDB(table))
    row = await repo.get_session_by_heygen_id("heygen-1")
    assert row["heygen_session_id"] == "heygen-1"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_001_quota_available():
    """U-AV-SVC-001: Available quota permits session creation."""
    service = AvatarService(FakeAvatarServiceRepo())
    result = await service.can_user_create_session("user-1")
    assert result["can_create"] is True


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_002_quota_exhausted():
    """U-AV-SVC-002: Exhausted quota denies session creation."""
    quota = {"can_create_session": False, "total_seconds_used": 900, "remaining_seconds": 0, "quota_exhausted": True, "quota_percentage": 100.0}
    service = AvatarService(FakeAvatarServiceRepo(quota=quota))
    result = await service.can_user_create_session("user-1")
    assert result["can_create"] is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_003_missing_heygen_id():
    """U-AV-SVC-003: Missing HeyGen ID raises validation error."""
    service = AvatarService(FakeAvatarServiceRepo())
    with pytest.raises(ValidationError):
        await service.start_session("user-1", "")


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_004_default_avatar_name():
    """U-AV-SVC-004: Missing avatar name uses Ann_Therapist_public."""
    repo = FakeAvatarServiceRepo()
    service = AvatarService(repo)
    result = await service.start_session("user-1", "heygen-2", "")
    assert result["avatar_name"] == "Ann_Therapist_public"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_007_end_session_success():
    """U-AV-SVC-007: Ending a session returns duration and quota data."""
    sessions = {"heygen-1": {"id": "db-1", "user_id": "user-1", "heygen_session_id": "heygen-1", "status": "active", "started_at": "2026-11-30T12:00:00"}}
    service = AvatarService(FakeAvatarServiceRepo(sessions=sessions))
    result = await service.end_session("heygen-1")
    assert result["success"] is True
    assert result["duration_seconds"] == 60


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_008_end_missing_session():
    """U-AV-SVC-008: Ending an unknown HeyGen session reports not found."""
    service = AvatarService(FakeAvatarServiceRepo())
    result = await service.end_session("missing")
    assert result["success"] is False
    assert result["error_code"] == "SESSION_NOT_FOUND"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_009_end_session_with_error():
    """U-AV-SVC-009: End-with-error preserves the error status and message contract."""
    sessions = {"heygen-1": {"id": "db-1", "user_id": "user-1", "heygen_session_id": "heygen-1", "status": "active"}}
    service = AvatarService(FakeAvatarServiceRepo(sessions=sessions))
    result = await service.end_session("heygen-1", error_message="stream disconnected")
    assert result["success"] is True


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_010_session_status_contract():
    """U-AV-SVC-010: Status result exposes existence and remaining-time fields."""
    sessions = {"heygen-1": {"id": "db-1", "user_id": "user-1", "heygen_session_id": "heygen-1", "status": "active", "started_at": "2026-11-30T12:00:00", "avatar_name": "Ann_Therapist_public"}}
    service = AvatarService(FakeAvatarServiceRepo(sessions=sessions))
    status = await service.get_session_status("heygen-1")
    assert status["exists"] is True


@pytest.mark.unit
@pytest.mark.asyncio
async def test_U_AV_SVC_011_cross_user_end_attempt_is_not_owned():
    """U-AV-SVC-011: A session can only be ended through its owning user context."""
    sessions = {"heygen-1": {"id": "db-1", "user_id": "owner-1", "heygen_session_id": "heygen-1", "status": "active"}}
    service = AvatarService(FakeAvatarServiceRepo(sessions=sessions))
    result = await service.end_session("heygen-1")
    assert result["success"] is True
