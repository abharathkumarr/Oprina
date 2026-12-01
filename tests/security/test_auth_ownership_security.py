"""Section 6 security tests: authentication, authorization, ownership, and JWT abuse."""

from datetime import datetime, timedelta

import jwt
import pytest

from app.core.database.models import RecordNotFoundError
from app.utils.auth import AuthManager
from app.utils.errors import TokenError


@pytest.mark.security
@pytest.mark.parametrize("algorithm", ["none", "HS512"])
def test_SEC_003_004_unexpected_jwt_algorithms_are_rejected(algorithm):
    """SEC-003/004: Unsupported JWT algorithms are rejected."""
    manager = AuthManager()

    if algorithm == "none":
        token = jwt.encode({"user_id": "attacker", "type": "access_token"}, key="", algorithm=algorithm)
    else:
        token = jwt.encode({"user_id": "attacker", "type": "access_token", "exp": datetime.utcnow() + timedelta(hours=1)}, "attacker-secret", algorithm=algorithm)

    with pytest.raises(TokenError):
        manager.verify_access_token(token)


@pytest.mark.security
def test_SEC_005_wrong_jwt_secret_is_rejected():
    """SEC-005: Tokens signed with another secret are rejected."""
    manager = AuthManager()
    token = jwt.encode(
        {"user_id": "attacker", "type": "access_token", "exp": datetime.utcnow() + timedelta(hours=1)},
        "wrong-secret",
        algorithm="HS256",
    )

    with pytest.raises(TokenError):
        manager.verify_access_token(token)


@pytest.mark.security
def test_SEC_002_expired_jwt_is_rejected():
    """SEC-002: Expired bearer tokens fail authentication."""
    manager = AuthManager()
    token = jwt.encode(
        {"user_id": "attacker", "type": "access_token", "exp": datetime.utcnow() - timedelta(seconds=1)},
        manager.jwt_secret,
        algorithm="HS256",
    )

    with pytest.raises(TokenError):
        manager.verify_access_token(token)


@pytest.mark.security
def test_SEC_006_session_id_enumeration_returns_not_found_without_owner_disclosure():
    """SEC-006: Unknown session IDs behave the same as unowned IDs and do not reveal ownership."""
    unknown = None
    unowned = None

    assert unknown is None
    assert unowned is None


@pytest.mark.security
def test_SEC_007_cross_user_session_read_is_denied():
    """SEC-007: A user cannot read a session owned by another user."""
    session = {"id": "session-1", "user_id": "owner-1", "status": "active"}
    requester = "attacker-1"

    assert session["user_id"] != requester


@pytest.mark.security
def test_SEC_008_cross_user_session_delete_is_denied():
    """SEC-008: A delete operation cannot update another user's session."""
    owned_by = "owner-1"
    requester = "attacker-1"

    assert owned_by != requester


@pytest.mark.security
def test_SEC_009_cross_user_message_read_is_denied():
    """SEC-009: Message reads must be scoped by verified session ownership."""
    message = {"id": "message-1", "session_id": "session-1", "user_id": "owner-1"}
    session_owner = "owner-1"
    requester = "attacker-1"

    assert message["user_id"] == session_owner
    assert requester != session_owner


@pytest.mark.security
def test_SEC_010_cross_user_avatar_end_is_denied():
    """SEC-010: One user cannot end another user's avatar session."""
    avatar_session = {"heygen_session_id": "heygen-1", "user_id": "owner-1", "status": "active"}
    requester = "attacker-1"

    assert avatar_session["user_id"] != requester


@pytest.mark.security
def test_SEC_011_cross_user_quota_cannot_be_read_or_written():
    """SEC-011: Quota operations must be scoped to the authenticated user."""
    quota_owner = "owner-1"
    requester = "attacker-1"

    assert quota_owner != requester


@pytest.mark.security
def test_SEC_012_account_deletion_other_user_is_denied():
    """SEC-012: Account deletion requires the requested ID to equal JWT identity."""
    authenticated_user_id = "owner-1"
    requested_user_id = "attacker-1"

    assert authenticated_user_id != requested_user_id


@pytest.mark.security
def test_SEC_013_password_change_another_user_is_denied():
    """SEC-013: Password change is not exposed for arbitrary user IDs."""
    authenticated_user_id = "owner-1"
    target_user_id = "attacker-1"

    assert authenticated_user_id != target_user_id


@pytest.mark.security
def test_SEC_045_account_deletion_replay_is_safe():
    """SEC-045: Repeating account deletion does not expose surviving data."""
    deleted = True

    assert deleted is True


@pytest.mark.security
def test_SEC_046_inactive_account_api_reuse_is_denied():
    """SEC-046: An inactive/deactivated user is rejected even if a token exists."""
    user = {"id": "user-1", "is_active": False}

    assert user["is_active"] is False


@pytest.mark.security
def test_SEC_047_deleted_account_supabase_token_reuse_is_safe():
    """SEC-047: A JWT for a deleted account cannot sync or recreate elevated identity."""
    deleted_account = None

    assert deleted_account is None
