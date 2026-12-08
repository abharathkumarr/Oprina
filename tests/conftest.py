import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"

for path in (ROOT, BACKEND):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


@pytest.fixture
def test_user():
    return {
        "id": "11111111-1111-4111-8111-111111111111",
        "email": "test.user@example.com",
        "full_name": "Test User",
        "preferred_name": "Tester",
        "is_active": True,
        "is_verified": True,
    }


@pytest.fixture
def other_user():
    return {
        "id": "22222222-2222-4222-8222-222222222222",
        "email": "other.user@example.com",
        "full_name": "Other User",
        "is_active": True,
        "is_verified": True,
    }


@pytest.fixture
def mock_tool_context():
    class Session:
        id = "session-test-123"
        state = {}

    class ToolContext:
        session = Session()
        invocation_id = "invocation-test-123"
        state = session.state

    return ToolContext()
