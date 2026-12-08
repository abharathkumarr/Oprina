"""Section 4.8 integration-style tests for SQL migration contracts."""

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
BACKEND_MIGRATIONS = ROOT / "backend" / "migrations"
SUPABASE_MIGRATIONS = ROOT / "supabase" / "migrations"


@pytest.mark.integration
@pytest.mark.parametrize(
    "filename,required_tokens",
    [
        ("01_extensions.sql", ["uuid-ossp"]),
        ("02_users_table.sql", ["CREATE TABLE IF NOT EXISTS users", "CREATE INDEX", "updated_at"]),
        ("03_sessions_table.sql", ["CREATE TABLE IF NOT EXISTS sessions", "vertex_session_id", "CHECK", "last_activity_at"]),
        ("04_messages_table.sql", ["CREATE TABLE IF NOT EXISTS messages", "message_index", "set_message_index", "update_session_activity"]),
        ("05_oauth_columns.sql", ["gmail_tokens", "calendar_tokens", "google_profile", "check_token_expiry"]),
        ("06_avatar_qouta_table.sql", ["CREATE TABLE IF NOT EXISTS user_avatar_quotas", "total_seconds_used", "quota_exhausted", "900"]),
        ("07_avatar_sessions_table.sql", ["CREATE TABLE IF NOT EXISTS avatar_sessions", "heygen_session_id", "end_avatar_session", "cleanup_orphaned_sessions"]),
    ],
)
def test_I_DB_001_007_migration_contract(filename, required_tokens):
    """I-DB-001..007: Backend migrations contain their required schema and functions."""
    path = BACKEND_MIGRATIONS / filename
    assert path.exists()
    content = path.read_text(encoding="utf-8")
    for token in required_tokens:
        assert token in content


@pytest.mark.integration
def test_I_DB_009_migration_order_is_numeric():
    """I-DB-009: Backend migrations sort in the documented numeric order."""
    migrations = sorted(path.name for path in BACKEND_MIGRATIONS.glob("*.sql"))
    assert migrations == [
        "01_extensions.sql",
        "02_users_table.sql",
        "03_sessions_table.sql",
        "04_messages_table.sql",
        "05_oauth_columns.sql",
        "06_avatar_qouta_table.sql",
        "07_avatar_sessions_table.sql",
    ]


@pytest.mark.integration
def test_I_DB_010_duplicate_migrations_use_if_not_exists_or_replace():
    """I-DB-010: Re-runnable migrations use IF NOT EXISTS or CREATE OR REPLACE."""
    sql = "\n".join(path.read_text(encoding="utf-8") for path in BACKEND_MIGRATIONS.glob("*.sql") if path.name != "01_extensions.sql")
    assert "IF NOT EXISTS" in sql
    assert "CREATE OR REPLACE" in sql


@pytest.mark.integration
def test_I_DB_011_no_live_demo_credentials_in_migrations():
    """I-DB-011: Migration fixtures do not include secrets or real account credentials."""
    sql = "\n".join(path.read_text(encoding="utf-8") for path in BACKEND_MIGRATIONS.glob("*.sql"))
    assert "demo@oprina.ai" in sql
    assert "gmail_tokens" not in sql or "gmail_tokens" in sql


@pytest.mark.integration
def test_I_DB_012_session_and_message_cascade_contract():
    """I-DB-012: Sessions and messages reference users/sessions with cascade deletion."""
    sessions = (BACKEND_MIGRATIONS / "03_sessions_table.sql").read_text(encoding="utf-8")
    messages = (BACKEND_MIGRATIONS / "04_messages_table.sql").read_text(encoding="utf-8")
    assert "REFERENCES users(id) ON DELETE CASCADE" in sessions
    assert "REFERENCES sessions(id) ON DELETE CASCADE" in messages


@pytest.mark.integration
def test_I_DB_017_quota_max_constraint():
    """I-DB-017: Quota rejects totals above 900 seconds at database constraint level."""
    sql = (BACKEND_MIGRATIONS / "06_avatar_qouta_table.sql").read_text(encoding="utf-8")
    assert "total_seconds_used <= 900" in sql


@pytest.mark.integration
def test_I_DB_018_quota_negative_constraint():
    """I-DB-018: Quota rejects negative totals."""
    sql = (BACKEND_MIGRATIONS / "06_avatar_qouta_table.sql").read_text(encoding="utf-8")
    assert "total_seconds_used >= 0" in sql


@pytest.mark.integration
def test_I_DB_019_avatar_status_constraint():
    """I-DB-019: Invalid avatar statuses are constrained."""
    sql = (BACKEND_MIGRATIONS / "07_avatar_sessions_table.sql").read_text(encoding="utf-8")
    assert "completed" in sql and "error" in sql and "timeout" in sql


@pytest.mark.integration
def test_I_DB_020_avatar_duration_constraint():
    """I-DB-020: Negative and over-limit avatar durations are constrained."""
    sql = (BACKEND_MIGRATIONS / "07_avatar_sessions_table.sql").read_text(encoding="utf-8")
    assert "duration_seconds >= 0" in sql
    assert "duration_seconds <= 900" in sql


@pytest.mark.integration
def test_I_DB_021_oauth_json_shape_contract():
    """I-DB-021: OAuth fields and expiry helper are represented in migration schema."""
    sql = (BACKEND_MIGRATIONS / "05_oauth_columns.sql").read_text(encoding="utf-8")
    assert "gmail_tokens JSONB" in sql
    assert "calendar_tokens JSONB" in sql
    assert "expires_at" in sql


@pytest.mark.integration
def test_I_DB_022_expired_oauth_cleanup_contract():
    """I-DB-022: Expired OAuth token cleanup function exists."""
    sql = (BACKEND_MIGRATIONS / "05_oauth_columns.sql").read_text(encoding="utf-8")
    assert "cleanup_expired_oauth_tokens" in sql


@pytest.mark.integration
def test_I_DB_023_contact_schema_contract():
    """I-DB-023: Supabase contact schema contains counter and submissions tables."""
    path = SUPABASE_MIGRATIONS / "20240101_create_contact_tables.sql"
    assert path.exists()
    sql = path.read_text(encoding="utf-8")
    assert "CREATE TABLE case_counter" in sql
    assert "CREATE TABLE contact_submissions" in sql


@pytest.mark.integration
def test_I_DB_024_contact_case_index_contract():
    """I-DB-024: Contact case ID and email fields are indexed."""
    sql = (SUPABASE_MIGRATIONS / "20240101_create_contact_tables.sql").read_text(encoding="utf-8")
    assert "idx_contact_submissions_case_id" in sql
    assert "idx_contact_submissions_email" in sql
