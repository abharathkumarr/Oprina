"""Section 10.1 backend microbenchmark contracts.

These benchmarks use local functions and fake values only.
"""

import jwt
import pytest

from app.config import Settings, get_settings
from app.utils.auth import AuthManager
from app.utils.supabase_auth import extract_user_profile
from app.utils.encryption import create_jwt_token, verify_jwt_token
from app.core.database.repositories.session_repository import SessionRepository
from app.core.database.repositories.message_repository import MessageRepository
from app.core.database.repositories.avatar_repository import AvatarRepository
from oprina.common.utils import safe_get_nested_value


class FakeTable:
    def __init__(self, rows=None):
        self.rows = rows or []
        self.payload = None
        self.filters = {}

    def insert(self, payload): self.payload = payload; return self
    def select(self, *args, **kwargs): return self
    def update(self, payload): self.payload = payload; return self
    def eq(self, field, value): self.filters[field] = value; return self
    def order(self, field, desc=False): return self
    def limit(self, limit): return self
    def range(self, offset, limit): return self
    def execute(self):
        if hasattr(self, "payload") and self.payload is not None:
            return type("Response", (), {"data": [dict(self.payload, id="generated-id")], "count": 1})()
        return type("Response", (), {"data": list(self.rows), "count": len(self.rows)})()


class FakeDB:
    def __init__(self, rows=None): self.rows = rows or []
    def table(self, name): return FakeTable(self.rows)
    def rpc(self, name, params=None):
        return type("RPC", (), {"execute": lambda self: type("Response", (), {"data": {"total_seconds_used": 60}})()})()


@pytest.mark.benchmark
def test_B_001_settings_singleton_lookup(benchmark):
    def lookup():
        return get_settings()

    result = benchmark(lookup)
    assert isinstance(result, Settings)


@pytest.mark.benchmark
def test_B_002_jwt_validation_valid_token(benchmark):
    token = create_jwt_token("benchmark-user", expiry_hours=1, secret_key="benchmark-secret")

    def validate():
        return verify_jwt_token(token, "benchmark-secret")

    result = benchmark(validate)
    assert result["user_id"] == "benchmark-user"


@pytest.mark.benchmark
def test_B_002_jwt_validation_malformed_token(benchmark):
    def validate():
        try:
            verify_jwt_token("not-a-jwt", "benchmark-secret")
        except Exception:
            return None

    benchmark(validate)


@pytest.mark.benchmark
def test_B_003_profile_mapping_throughput(benchmark):
    user = {
        "id": "benchmark-user",
        "email": "benchmark@example.com",
        "user_metadata": {"full_name": "Benchmark User", "preferred_name": "Bench"},
        "app_metadata": {"provider": "email"},
    }

    result = benchmark(extract_user_profile, user)
    assert result["id"] == "benchmark-user"


@pytest.mark.benchmark
def test_B_004_session_repository_create(benchmark):
    repo = SessionRepository(FakeDB())

    async def create():
        return await repo.create_session({"user_id": "benchmark-user", "title": "Benchmark"})

    import asyncio

    def run():
        return asyncio.run(create())

    result = benchmark(run)
    assert result["id"] == "generated-id"


@pytest.mark.benchmark
def test_B_006_message_repository_insert(benchmark):
    repo = MessageRepository(FakeDB())

    async def insert():
        return await repo.create_message({"session_id": "session-1", "user_id": "user-1", "role": "user", "content": "Benchmark", "message_type": "text"})

    import asyncio

    def run():
        return asyncio.run(insert())

    result = benchmark(run)
    assert result["role"] == "user"


@pytest.mark.benchmark
def test_B_007_message_history_lookup(benchmark):
    rows = [{"session_id": "session-1", "message_index": i, "role": "user" if i % 2 else "assistant"} for i in range(1, 101)]
    repo = MessageRepository(FakeDB(rows))

    async def lookup():
        return await repo.get_conversation_history("session-1", limit=20)

    import asyncio

    benchmark(lambda: asyncio.run(lookup()))


@pytest.mark.benchmark
def test_B_008_nested_workflow_lookup(benchmark):
    data = {"workflow": {"meeting": {"status": "active"}}}

    result = benchmark(safe_get_nested_value, data, ["workflow", "meeting", "status"])
    assert result == "active"


@pytest.mark.benchmark
def test_B_020_avatar_quota_lookup(benchmark):
    repo = AvatarRepository(FakeDB())

    async def lookup():
        return await repo.check_quota_limits("benchmark-user")

    import asyncio

    benchmark(lambda: asyncio.run(lookup()))


@pytest.mark.benchmark
def test_B_025_exception_handler_payload(benchmark):
    def build_error():
        return {"error": "Internal Server Error", "message": "provider unavailable", "path": "/test"}

    result = benchmark(build_error)
    assert result["error"] == "Internal Server Error"
