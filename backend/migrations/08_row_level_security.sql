-- =====================================================================
-- Migration: 08_row_level_security.sql
-- Description: Enable Row-Level Security (RLS) on all user-data tables
--              so that Postgres itself enforces per-user data isolation,
--              independent of application-layer filtering.
-- Date: 2026-07-23
--
-- Context:
--   users.id (and every *.user_id foreign key) stores the Supabase Auth
--   UUID directly (see backend/app/api/dependencies.py:
--   "id": user_profile["id"]  # Use Supabase UUID).
--   This means auth.uid() - the UUID Supabase embeds in every request
--   JWT - matches these columns exactly, so RLS policies keyed on
--   auth.uid() correctly scope rows to their owner.
--
-- Important limitation (documented, not hidden):
--   The Oprina backend (app/core/database/connection.py) connects to
--   Supabase using SUPABASE_SERVICE_KEY. The service role bypasses RLS
--   by design (Postgres BYPASSRLS), so these policies do NOT add
--   protection against the backend's own queries - those are already
--   isolated by explicit `WHERE user_id = ...` clauses in the
--   repository layer (app/core/database/repositories/*).
--
--   What RLS DOES add: if any table is ever queried directly with the
--   SUPABASE_ANON_KEY (e.g. a future frontend Supabase call, a
--   misconfigured script, or Supabase's auto-generated REST/GraphQL
--   API), Postgres will still refuse to return another user's rows.
--   This is defense-in-depth, not the primary isolation mechanism.
-- =====================================================================

-- ---------------------------------------------------------------------
-- users
-- ---------------------------------------------------------------------
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS users_select_own ON users;
CREATE POLICY users_select_own ON users
    FOR SELECT
    USING (auth.uid() = id);

DROP POLICY IF EXISTS users_update_own ON users;
CREATE POLICY users_update_own ON users
    FOR UPDATE
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

-- No client-side INSERT/DELETE policy: user rows are created by the
-- backend (service role) immediately after Supabase Auth signup, and
-- account deletion goes through the dedicated delete-user edge function.

-- ---------------------------------------------------------------------
-- sessions
-- ---------------------------------------------------------------------
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS sessions_select_own ON sessions;
CREATE POLICY sessions_select_own ON sessions
    FOR SELECT
    USING (auth.uid() = user_id);

DROP POLICY IF EXISTS sessions_insert_own ON sessions;
CREATE POLICY sessions_insert_own ON sessions
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS sessions_update_own ON sessions;
CREATE POLICY sessions_update_own ON sessions
    FOR UPDATE
    USING (auth.uid() = user_id)
    WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS sessions_delete_own ON sessions;
CREATE POLICY sessions_delete_own ON sessions
    FOR DELETE
    USING (auth.uid() = user_id);

-- ---------------------------------------------------------------------
-- messages
-- ---------------------------------------------------------------------
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS messages_select_own ON messages;
CREATE POLICY messages_select_own ON messages
    FOR SELECT
    USING (auth.uid() = user_id);

DROP POLICY IF EXISTS messages_insert_own ON messages;
CREATE POLICY messages_insert_own ON messages
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS messages_delete_own ON messages;
CREATE POLICY messages_delete_own ON messages
    FOR DELETE
    USING (auth.uid() = user_id);

-- No UPDATE policy: messages are treated as immutable conversation history.

-- ---------------------------------------------------------------------
-- user_avatar_quotas
-- ---------------------------------------------------------------------
ALTER TABLE user_avatar_quotas ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS avatar_quotas_select_own ON user_avatar_quotas;
CREATE POLICY avatar_quotas_select_own ON user_avatar_quotas
    FOR SELECT
    USING (auth.uid() = user_id);

-- Quota writes only ever happen through backend functions
-- (get_or_create_user_quota / update_quota_usage) called with the
-- service role, so no client-side INSERT/UPDATE policy is defined.

-- ---------------------------------------------------------------------
-- avatar_sessions
-- ---------------------------------------------------------------------
ALTER TABLE avatar_sessions ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS avatar_sessions_select_own ON avatar_sessions;
CREATE POLICY avatar_sessions_select_own ON avatar_sessions
    FOR SELECT
    USING (auth.uid() = user_id);

-- Avatar session writes go through backend service-role calls
-- (start/end session), so no client-side INSERT/UPDATE policy is defined.

-- ---------------------------------------------------------------------
-- Verification
-- ---------------------------------------------------------------------
SELECT
    tablename,
    rowsecurity AS rls_enabled
FROM pg_tables
WHERE schemaname = 'public'
  AND tablename IN ('users', 'sessions', 'messages', 'user_avatar_quotas', 'avatar_sessions')
ORDER BY tablename;

DO $$
BEGIN
    RAISE NOTICE '✅ Row-Level Security enabled on users, sessions, messages, user_avatar_quotas, avatar_sessions';
    RAISE NOTICE 'ℹ️  Backend service-role queries bypass RLS by design; isolation there is enforced by repository-layer user_id filters.';
    RAISE NOTICE 'ℹ️  RLS protects against direct anon-key / auto-generated API access.';
END $$;
