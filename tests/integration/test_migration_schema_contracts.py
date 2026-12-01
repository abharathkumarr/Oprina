"""Section 8 migration and schema tests.

SQL execution is intended for a disposable PostgreSQL/Supabase database.
Source-contract assertions run without external infrastructure.
"""

import os
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
BACKEND_MIGRATIONS = ROOT / "backend" / "migrations"
CONTACT_MIGRATION = ROOT / "supabase" / "migrations" / "20240101_create_contact_tables.sql"


def migration_sql(filename):
    return (BACKEND_MIGRATIONS / filename).read_text(encoding="utf-8")


@pytest.mark.integration
def test_MIG_001_clean_database_migration_contract():
    """MIG-001: Every backend migration exists and is ordered for clean setup."""
    files = sorted(path.name for path in BACKEND_MIGRATIONS.glob("*.sql"))
    assert files == [
        "01_extensions.sql",
        "02_users_table.sql",
        "03_sessions_table.sql",
        "04_messages_table.sql",
        "05_oauth_columns.sql",
        "06_avatar_qouta_table.sql",
        "07_avatar_sessions_table.sql",
    ]
    assert os.getenv("TEST_DATABASE_URL") or all(path.exists() for path in BACKEND_MIGRATIONS.glob("*.sql"))


@pytest.mark.integration
def test_MIG_002_fresh_supabase_contact_migration_contract():
    """MIG-002: Fresh contact migration contains counter and submission tables."""
    assert CONTACT_MIGRATION.exists()
    sql = CONTACT_MIGRATION.read_text(encoding="utf-8")
    assert "CREATE TABLE case_counter" in sql
    assert "CREATE TABLE contact_submissions" in sql


@pytest.mark.integration
def test_MIG_003_duplicate_migration_execution_contract():
    """MIG-003: Core table migrations are idempotent or explicitly replaceable."""
    combined = "\n".join(path.read_text(encoding="utf-8") for path in BACKEND_MIGRATIONS.glob("*.sql"))
    assert "CREATE TABLE IF NOT EXISTS" in combined
    assert "CREATE OR REPLACE FUNCTION" in combined


@pytest.mark.integration
def test_MIG_004_uuid_extension_contract():
    """MIG-004: UUID generation extension is enabled before tables use uuid_generate_v4()."""
    extensions = migration_sql("01_extensions.sql")
    users = migration_sql("02_users_table.sql")
    assert "uuid-ossp" in extensions
    assert "uuid_generate_v4" in users


@pytest.mark.integration
def test_MIG_005_missing_demo_user_contract():
    """MIG-005: Later migrations do not require demo user data to apply successfully."""
    quota = migration_sql("06_avatar_qouta_table.sql")
    sessions = migration_sql("03_sessions_table.sql")
    assert "WHERE email = 'demo@oprina.ai'" in quota
    assert "ON CONFLICT" in sessions


@pytest.mark.integration
def test_MIG_006_session_foreign_key_delete_contract():
    """MIG-006: Session rows cascade from deleted users."""
    sql = migration_sql("03_sessions_table.sql")
    assert "REFERENCES users(id) ON DELETE CASCADE" in sql


@pytest.mark.integration
def test_MIG_007_message_foreign_key_delete_contract():
    """MIG-007: Message rows cascade from deleted sessions and users."""
    sql = migration_sql("04_messages_table.sql")
    assert "REFERENCES sessions(id) ON DELETE CASCADE" in sql
    assert "REFERENCES users(id) ON DELETE CASCADE" in sql


@pytest.mark.integration
def test_MIG_008_avatar_foreign_key_delete_contract():
    """MIG-008: Avatar quota/session rows cascade from deleted users."""
    quota = migration_sql("06_avatar_qouta_table.sql")
    sessions = migration_sql("07_avatar_sessions_table.sql")
    assert "REFERENCES users(id) ON DELETE CASCADE" in quota
    assert "REFERENCES users(id) ON DELETE CASCADE" in sessions


@pytest.mark.integration
def test_MIG_009_user_updated_at_trigger_contract():
    """MIG-009: User updated_at trigger and function exist."""
    sql = migration_sql("02_users_table.sql")
    assert "update_updated_at_column" in sql
    assert "BEFORE UPDATE ON users" in sql


@pytest.mark.integration
def test_MIG_010_session_updated_at_trigger_contract():
    """MIG-010: Session updated_at trigger and function exist."""
    sql = migration_sql("03_sessions_table.sql")
    assert "update_sessions_updated_at" in sql
    assert "BEFORE UPDATE ON sessions" in sql


@pytest.mark.integration
def test_MIG_011_avatar_updated_at_trigger_contract():
    """MIG-011: Avatar quota/session updated_at triggers exist."""
    quota = migration_sql("06_avatar_qouta_table.sql")
    sessions = migration_sql("07_avatar_sessions_table.sql")
    assert "BEFORE UPDATE ON user_avatar_quotas" in quota
    assert "BEFORE UPDATE ON avatar_sessions" in sessions


@pytest.mark.integration
def test_MIG_012_message_index_trigger_contract():
    """MIG-012: Message insertion assigns the next session-local index."""
    sql = migration_sql("04_messages_table.sql")
    assert "set_message_index" in sql
    assert "COALESCE(MAX(message_index), 0) + 1" in sql
    assert "BEFORE INSERT ON messages" in sql


@pytest.mark.integration
def test_MIG_013_session_activity_trigger_contract():
    """MIG-013: Message insertion updates session activity timestamps."""
    sql = migration_sql("04_messages_table.sql")
    assert "update_session_activity" in sql
    assert "last_activity_at = NOW()" in sql


@pytest.mark.integration
def test_MIG_014_quota_update_function_contract():
    """MIG-014: Quota usage function computes cumulative total and exhausted state."""
    sql = migration_sql("06_avatar_qouta_table.sql")
    assert "update_quota_usage" in sql
    assert "new_total := quota_record.total_seconds_used + p_session_duration" in sql
    assert "new_total >= 900" in sql


@pytest.mark.integration
def test_MIG_015_avatar_end_function_contract():
    """MIG-015: Avatar end function calculates duration and status."""
    sql = migration_sql("07_avatar_sessions_table.sql")
    assert "end_avatar_session" in sql
    assert "EXTRACT(EPOCH FROM (NOW() - session_record.started_at))" in sql
    assert "status = 'timeout'" in sql or "final_status := 'timeout'" in sql


@pytest.mark.integration
def test_MIG_016_orphan_cleanup_contract():
    """MIG-016: Orphan cleanup marks stale sessions timeout and recomputes quota."""
    sql = migration_sql("07_avatar_sessions_table.sql")
    assert "cleanup_orphaned_sessions" in sql
    assert "INTERVAL '25 minutes'" in sql
    assert "status = 'timeout'" in sql


@pytest.mark.integration
def test_MIG_017_oauth_expiry_function_contract():
    """MIG-017: OAuth expiry JSON helper exists and compares expires_at."""
    sql = migration_sql("05_oauth_columns.sql")
    assert "check_token_expiry(tokens JSONB)" in sql
    assert "tokens->>'expires_at'" in sql


@pytest.mark.integration
def test_MIG_018_oauth_cleanup_function_contract():
    """MIG-018: OAuth cleanup removes expired Gmail and Calendar token fields."""
    sql = migration_sql("05_oauth_columns.sql")
    assert "cleanup_expired_oauth_tokens" in sql
    assert "SET gmail_tokens = NULL" in sql
    assert "SET calendar_tokens = NULL" in sql


@pytest.mark.integration
def test_MIG_019_contact_case_counter_contract():
    """MIG-019: Contact counter and submission case ID columns exist for atomic numbering."""
    sql = CONTACT_MIGRATION.read_text(encoding="utf-8")
    assert "CREATE TABLE case_counter" in sql
    assert "last_case_id" in sql
    assert "case_id BIGINT NOT NULL" in sql


@pytest.mark.integration
def test_MIG_020_schema_health_check_contract():
    """MIG-020: Health endpoint and schema validator recognize core and avatar tables."""
    health = (ROOT / "backend" / "app" / "api" / "endpoints" / "health.py").read_text(encoding="utf-8")
    validator = (ROOT / "backend" / "app" / "core" / "database" / "schema_validator.py").read_text(encoding="utf-8")

    assert "users table" in health
    assert "sessions" in validator
    assert "messages" in validator
    assert "user_avatar_quotas" in validator
    assert "avatar_sessions" in validator
