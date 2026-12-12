-- =============================================================================
-- COMBINED LOCAL SETUP SCRIPT (run once, for local development only)
-- =============================================================================
-- This file concatenates all of the individual numbered migration files in
-- this folder (001_*.sql, ..., 08_row_level_security.sql) into a single
-- script, so a fresh local Supabase instance can be fully provisioned with
-- one run instead of applying each migration file individually.
--
-- Usage: paste this file's contents into the Supabase SQL editor (or run it
-- via `psql`) against a brand-new local/dev project, once, during initial
-- setup. See docs/local-setup.md, Step 8, for the full setup sequence this
-- fits into.
--
-- This is NOT a replacement for the individual migration files, which
-- remain the source of truth and should still be applied individually in
-- numeric order for any environment that already has some migrations
-- applied (to avoid re-running already-applied statements).
-- =============================================================================

-- =============================================================================
-- ENABLE REQUIRED EXTENSIONS
-- =============================================================================

-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Success message
DO $$
BEGIN
    RAISE NOTICE '✅ Extensions enabled successfully!';
    RAISE NOTICE '🔧 UUID generation available';
END $$;-- =====================================================================
-- Migration: 001_create_users_table.sql
-- Description: Create users table with all required fields for Oprina API
-- Date: 2025-06-14
-- =====================================================================

-- Enable UUID extension if not exists
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Authentication Fields
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255), -- NULL for OAuth-only users
    
    -- Profile Fields (Your UI Requirements)
    full_name VARCHAR(255),           -- Main name field from UI
    preferred_name VARCHAR(255),      -- Optional nickname from UI  
    display_name VARCHAR(255),        -- Keep for compatibility
    avatar_url TEXT,
    
    -- Preferences (Your UI Requirements)
    work_type VARCHAR(100),           -- Dropdown: "What best describes your work?"
    ai_preferences TEXT,              -- Text area: "What personal preferences should Oprina consider?"
    
    -- System Preferences (Generic)
    preferences JSONB DEFAULT '{}',   -- For additional settings
    timezone VARCHAR(50) DEFAULT 'UTC',
    language VARCHAR(10) DEFAULT 'en',
    
    -- Account Status
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    is_verified BOOLEAN DEFAULT FALSE NOT NULL,
    email_verified_at TIMESTAMP WITH TIME ZONE,
    
    -- OAuth Integration Flags
    has_google_oauth BOOLEAN DEFAULT FALSE NOT NULL,
    has_microsoft_oauth BOOLEAN DEFAULT FALSE NOT NULL,
    
    -- Activity Tracking
    last_login_at TIMESTAMP WITH TIME ZONE,
    last_activity_at TIMESTAMP WITH TIME ZONE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);
CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at);
CREATE INDEX IF NOT EXISTS idx_users_last_login ON users(last_login_at);
CREATE INDEX IF NOT EXISTS idx_users_work_type ON users(work_type);

-- Create trigger to automatically update updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Add comments for documentation
COMMENT ON TABLE users IS 'User accounts for Oprina API with profile and preferences';
COMMENT ON COLUMN users.email IS 'User email address (unique, required)';
COMMENT ON COLUMN users.password_hash IS 'Bcrypt hashed password (NULL for OAuth-only users)';
COMMENT ON COLUMN users.full_name IS 'Users full name (main name field for UI)';
COMMENT ON COLUMN users.preferred_name IS 'Users preferred name/nickname (optional)';
COMMENT ON COLUMN users.work_type IS 'What best describes your work (from UI dropdown)';
COMMENT ON COLUMN users.ai_preferences IS 'Personal preferences for AI responses (from UI text area)';
COMMENT ON COLUMN users.preferences IS 'Additional user preferences as JSON';
COMMENT ON COLUMN users.is_active IS 'Whether user account is active (for soft delete)';
COMMENT ON COLUMN users.has_google_oauth IS 'Whether user has connected Google OAuth';
COMMENT ON COLUMN users.has_microsoft_oauth IS 'Whether user has connected Microsoft OAuth';

-- Insert example data for testing (optional - remove in production)
INSERT INTO users (
    email, 
    full_name, 
    preferred_name, 
    work_type, 
    ai_preferences,
    is_active,
    is_verified
) VALUES (
    'demo@oprina.ai',
    'Demo User',
    'Demo',
    'Software Developer', 
    'Please provide detailed explanations and focus on code examples',
    TRUE,
    TRUE
) ON CONFLICT (email) DO NOTHING;

-- Verify table was created successfully
SELECT 
    'Users table created successfully' as status,
    COUNT(*) as total_users
FROM users;-- =====================================================================
-- Migration: 02_create_sessions_table.sql
-- Description: Create sessions table for chat session management
-- Date: 2025-06-15
-- =====================================================================

-- Create sessions table
CREATE TABLE IF NOT EXISTS sessions (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- User Relationship
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Vertex AI Integration
    vertex_session_id TEXT, -- Links to Google Cloud Vertex AI session
    
    -- Session Management
    status VARCHAR(50) DEFAULT 'active' NOT NULL, -- active, ended, deleted
    title VARCHAR(500) DEFAULT 'New Chat', -- For UI display in sidebar
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    last_activity_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Constraints
    CHECK (status IN ('active', 'ended', 'deleted'))
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);
CREATE INDEX IF NOT EXISTS idx_sessions_activity ON sessions(last_activity_at DESC);
CREATE INDEX IF NOT EXISTS idx_sessions_vertex_id ON sessions(vertex_session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_created_at ON sessions(created_at DESC);

-- Create trigger to automatically update updated_at
CREATE OR REPLACE FUNCTION update_sessions_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_sessions_updated_at 
    BEFORE UPDATE ON sessions 
    FOR EACH ROW 
    EXECUTE FUNCTION update_sessions_updated_at();

-- Add comments for documentation
COMMENT ON TABLE sessions IS 'Chat sessions between users and AI agent';
COMMENT ON COLUMN sessions.user_id IS 'Reference to user who owns this session';
COMMENT ON COLUMN sessions.vertex_session_id IS 'Google Cloud Vertex AI session identifier';
COMMENT ON COLUMN sessions.status IS 'Session lifecycle status (active, ended, deleted)';
COMMENT ON COLUMN sessions.title IS 'Display title for session in UI sidebar';
COMMENT ON COLUMN sessions.last_activity_at IS 'Timestamp of last message in session';

-- Insert example data for testing (optional - remove in production)
INSERT INTO sessions (
    user_id,
    title,
    status
) SELECT 
    id,
    'Welcome Chat - Voice Enabled',
    'active'
FROM users 
WHERE email = 'demo@oprina.ai'
ON CONFLICT DO NOTHING;

-- Verify table was created successfully
SELECT 
    'Sessions table created successfully' as status,
    COUNT(*) as total_sessions
FROM sessions;-- =====================================================================
-- Migration: 03_create_messages_table.sql
-- Description: Create messages table for storing chat conversation history
-- Date: 2025-06-15
-- =====================================================================

-- Create messages table
CREATE TABLE IF NOT EXISTS messages (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Relationships
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Message Content
    role VARCHAR(50) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    
    -- Voice Integration
    message_type VARCHAR(50) DEFAULT 'text' NOT NULL, -- 'voice', 'text'
    voice_metadata JSONB DEFAULT '{}' NOT NULL,
    
    -- Message Ordering
    message_index INTEGER NOT NULL,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Constraints
    UNIQUE(session_id, message_index),
    CHECK (message_type IN ('voice', 'text')),
    CHECK (message_index > 0)
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_messages_session_id ON messages(session_id);
CREATE INDEX IF NOT EXISTS idx_messages_user_id ON messages(user_id);
CREATE INDEX IF NOT EXISTS idx_messages_role ON messages(role);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at);
CREATE INDEX IF NOT EXISTS idx_messages_order ON messages(session_id, message_index);
CREATE INDEX IF NOT EXISTS idx_messages_type ON messages(message_type);

-- Function to auto-set message_index
CREATE OR REPLACE FUNCTION set_message_index()
RETURNS TRIGGER AS $$
BEGIN
    -- Get next message index for this session
    SELECT COALESCE(MAX(message_index), 0) + 1
    INTO NEW.message_index
    FROM messages
    WHERE session_id = NEW.session_id;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Function to update session activity when messages are added
CREATE OR REPLACE FUNCTION update_session_activity()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE sessions 
    SET 
        last_activity_at = NOW(), 
        updated_at = NOW()
    WHERE id = NEW.session_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to auto-set message index (only when not provided)
CREATE TRIGGER trigger_set_message_index
    BEFORE INSERT ON messages
    FOR EACH ROW
    WHEN (NEW.message_index IS NULL)
    EXECUTE FUNCTION set_message_index();

-- Trigger to auto-update session activity
CREATE TRIGGER trigger_update_session_activity
    AFTER INSERT ON messages
    FOR EACH ROW
    EXECUTE FUNCTION update_session_activity();

-- Add comments for documentation
COMMENT ON TABLE messages IS 'Chat messages within sessions (user and assistant responses)';
COMMENT ON COLUMN messages.session_id IS 'Reference to session this message belongs to';
COMMENT ON COLUMN messages.user_id IS 'Reference to user (for data ownership)';
COMMENT ON COLUMN messages.role IS 'Message sender: user or assistant';
COMMENT ON COLUMN messages.content IS 'Message text content (transcribed for voice)';
COMMENT ON COLUMN messages.message_type IS 'Source type: voice input or text input';
COMMENT ON COLUMN messages.voice_metadata IS 'Voice processing metadata (duration, confidence, etc.)';
COMMENT ON COLUMN messages.message_index IS 'Order of message within session (auto-generated)';

-- Insert example data for testing (optional - remove in production)
INSERT INTO messages (
    session_id,
    user_id,
    role,
    content,
    message_type,
    voice_metadata,
    message_index
) SELECT 
    s.id,
    s.user_id,
    'user',
    'Hello Oprina, can you help me with my tasks today?',
    'voice',
    '{"duration": 3.2, "confidence": 0.95, "language": "en-US"}'::jsonb,
    1
FROM sessions s
JOIN users u ON s.user_id = u.id
WHERE u.email = 'demo@oprina.ai' 
  AND s.title = 'Welcome Chat - Voice Enabled'
ON CONFLICT DO NOTHING;

INSERT INTO messages (
    session_id,
    user_id,
    role,
    content,
    message_type,
    voice_metadata,
    message_index
) SELECT 
    s.id,
    s.user_id,
    'assistant',
    'Hello! I''d be happy to help you with your tasks. I can assist with email management, calendar scheduling, and various productivity tasks. What would you like to work on first?',
    'text',
    '{}'::jsonb,
    2
FROM sessions s
JOIN users u ON s.user_id = u.id
WHERE u.email = 'demo@oprina.ai' 
  AND s.title = 'Welcome Chat - Voice Enabled'
ON CONFLICT DO NOTHING;

-- Verify table was created successfully
SELECT 
    'Messages table created successfully' as status,
    COUNT(*) as total_messages,
    COUNT(CASE WHEN role = 'user' THEN 1 END) as user_messages,
    COUNT(CASE WHEN role = 'assistant' THEN 1 END) as assistant_messages,
    COUNT(CASE WHEN message_type = 'voice' THEN 1 END) as voice_messages
FROM messages;-- =====================================================================
-- Migration: 05_add_oauth_support.sql
-- Description: Add OAuth support to existing users table (SIMPLIFIED)
-- Date: 2025-01-01
-- =====================================================================

-- Add OAuth-related columns to existing users table
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS google_user_id TEXT,
ADD COLUMN IF NOT EXISTS gmail_tokens JSONB,
ADD COLUMN IF NOT EXISTS calendar_tokens JSONB,
ADD COLUMN IF NOT EXISTS google_profile JSONB;

-- Create simple indexes for OAuth lookups
CREATE INDEX IF NOT EXISTS idx_users_google_user_id ON users(google_user_id);

-- Simple function to check if tokens are expired
CREATE OR REPLACE FUNCTION check_token_expiry(tokens JSONB)
RETURNS BOOLEAN AS $$
BEGIN
    -- Check if tokens exist and are not expired
    IF tokens IS NULL OR tokens = '{}' THEN
        RETURN FALSE;
    END IF;
    
    -- Check if expires_at exists
    IF NOT (tokens ? 'expires_at') THEN
        RETURN FALSE;
    END IF;
    
    -- Check expiry (tokens contain expires_at timestamp)
    IF (tokens->>'expires_at')::timestamp < NOW() THEN
        RETURN FALSE;
    END IF;
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql;

-- Simple function to clean expired tokens
CREATE OR REPLACE FUNCTION cleanup_expired_oauth_tokens()
RETURNS INTEGER AS $$
DECLARE
    gmail_count INTEGER;
    calendar_count INTEGER;
BEGIN
    -- Clean expired Gmail tokens
    UPDATE users 
    SET gmail_tokens = NULL 
    WHERE gmail_tokens IS NOT NULL 
    AND NOT check_token_expiry(gmail_tokens);
    
    GET DIAGNOSTICS gmail_count = ROW_COUNT;
    
    -- Clean expired Calendar tokens
    UPDATE users 
    SET calendar_tokens = NULL 
    WHERE calendar_tokens IS NOT NULL 
    AND NOT check_token_expiry(calendar_tokens);
    
    GET DIAGNOSTICS calendar_count = ROW_COUNT;
    
    -- Return total count
    RETURN gmail_count + calendar_count;
END;
$$ LANGUAGE plpgsql;

-- Add comments
COMMENT ON COLUMN users.google_user_id IS 'Google OAuth user ID for login authentication';
COMMENT ON COLUMN users.gmail_tokens IS 'Gmail OAuth tokens (access_token, refresh_token, expires_at)';
COMMENT ON COLUMN users.calendar_tokens IS 'Calendar OAuth tokens (access_token, refresh_token, expires_at)';
COMMENT ON COLUMN users.google_profile IS 'Google profile information from OAuth (name, picture, etc.)';

-- Success message
SELECT 'OAuth support migration completed successfully' AS status;-- =====================================================================
-- Migration: 006_create_avatar_quotas_table.sql
-- Description: Create user avatar quotas table for 20-minute lifetime limit tracking
-- Date: 2025-06-16
-- =====================================================================

-- Create user_avatar_quotas table
CREATE TABLE IF NOT EXISTS user_avatar_quotas (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- User Relationship (Foreign Key)
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Quota Tracking (20-minute lifetime limit)
    total_seconds_used INTEGER DEFAULT 0 NOT NULL,
    quota_exhausted BOOLEAN DEFAULT FALSE NOT NULL,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Constraints
    UNIQUE(user_id), -- One quota record per user
    CHECK (total_seconds_used >= 0),
    CHECK (total_seconds_used <= 900) -- 15 minutes max
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_avatar_quotas_user_id ON user_avatar_quotas(user_id);
CREATE INDEX IF NOT EXISTS idx_avatar_quotas_exhausted ON user_avatar_quotas(quota_exhausted);
CREATE INDEX IF NOT EXISTS idx_avatar_quotas_usage ON user_avatar_quotas(total_seconds_used);

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_avatar_quotas_updated_at 
    BEFORE UPDATE ON user_avatar_quotas 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Function to get or create quota for a user
CREATE OR REPLACE FUNCTION get_or_create_user_quota(p_user_id UUID)
RETURNS user_avatar_quotas AS $$
DECLARE
    quota_record user_avatar_quotas;
BEGIN
    -- Try to get existing quota
    SELECT * INTO quota_record 
    FROM user_avatar_quotas 
    WHERE user_id = p_user_id;
    
    -- If no quota exists, create one
    IF NOT FOUND THEN
        INSERT INTO user_avatar_quotas (user_id, total_seconds_used, quota_exhausted)
        VALUES (p_user_id, 0, FALSE)
        RETURNING * INTO quota_record;
    END IF;
    
    RETURN quota_record;
END;
$$ LANGUAGE plpgsql;

-- Function to update quota usage
CREATE OR REPLACE FUNCTION update_quota_usage(p_user_id UUID, p_session_duration INTEGER)
RETURNS user_avatar_quotas AS $$
DECLARE
    quota_record user_avatar_quotas;
    new_total INTEGER;
BEGIN
    -- Get current quota
    SELECT * INTO quota_record 
    FROM user_avatar_quotas 
    WHERE user_id = p_user_id;
    
    -- Calculate new total
    new_total := quota_record.total_seconds_used + p_session_duration;
    
    -- Update quota
    UPDATE user_avatar_quotas 
    SET 
        total_seconds_used = new_total,
        quota_exhausted = (new_total >= 900), -- 15 minutes
        updated_at = NOW()
    WHERE user_id = p_user_id
    RETURNING * INTO quota_record;
    
    RETURN quota_record;
END;
$$ LANGUAGE plpgsql;

-- Add comments for documentation
COMMENT ON TABLE user_avatar_quotas IS 'Avatar streaming quotas - 20 minute lifetime limit per user';
COMMENT ON COLUMN user_avatar_quotas.user_id IS 'Reference to user (one quota per user)';
COMMENT ON COLUMN user_avatar_quotas.total_seconds_used IS 'Total seconds of avatar streaming used (lifetime)';
COMMENT ON COLUMN user_avatar_quotas.quota_exhausted IS 'Whether user has exhausted 20-minute limit';

-- Insert quota for demo user if exists
INSERT INTO user_avatar_quotas (user_id, total_seconds_used, quota_exhausted)
SELECT id, 0, FALSE
FROM users 
WHERE email = 'demo@oprina.ai'
ON CONFLICT (user_id) DO NOTHING;

-- Verify table was created successfully
SELECT 
    'Avatar quotas table created successfully' as status,
    COUNT(*) as total_quotas
FROM user_avatar_quotas;-- =====================================================================
-- Migration: 007_create_avatar_sessions_table.sql
-- Description: Create avatar sessions table to track HeyGen streaming sessions
-- Date: 2025-06-16
-- =====================================================================

-- Create avatar_sessions table
CREATE TABLE IF NOT EXISTS avatar_sessions (
    -- Primary Key
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- User Relationship (Foreign Key)
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- HeyGen Integration
    heygen_session_id TEXT NOT NULL UNIQUE,
    
    -- Session Timing
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    ended_at TIMESTAMP WITH TIME ZONE,
    duration_seconds INTEGER,
    
    -- Session Status
    status VARCHAR(50) DEFAULT 'active' NOT NULL,
    
    -- Optional Metadata
    avatar_name VARCHAR(255) DEFAULT 'Ann_Therapist_public',
    error_message TEXT,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Constraints
    CHECK (status IN ('active', 'completed', 'error', 'timeout')),
    CHECK (duration_seconds IS NULL OR duration_seconds >= 0),
    CHECK (duration_seconds IS NULL OR duration_seconds <= 900) -- 15 minutes max
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_avatar_sessions_user_id ON avatar_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_avatar_sessions_heygen_id ON avatar_sessions(heygen_session_id);
CREATE INDEX IF NOT EXISTS idx_avatar_sessions_status ON avatar_sessions(status);
CREATE INDEX IF NOT EXISTS idx_avatar_sessions_started_at ON avatar_sessions(started_at DESC);
CREATE INDEX IF NOT EXISTS idx_avatar_sessions_active ON avatar_sessions(user_id, status) WHERE status = 'active';

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_avatar_sessions_updated_at 
    BEFORE UPDATE ON avatar_sessions 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Function to end a session and calculate duration
CREATE OR REPLACE FUNCTION end_avatar_session(p_heygen_session_id TEXT, p_error_message TEXT DEFAULT NULL)
RETURNS avatar_sessions AS $$
DECLARE
    session_record avatar_sessions;
    calculated_duration INTEGER;
    final_status VARCHAR(50);
BEGIN
    -- Get the session
    SELECT * INTO session_record 
    FROM avatar_sessions 
    WHERE heygen_session_id = p_heygen_session_id 
    AND status = 'active';
    
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Active session not found for heygen_session_id: %', p_heygen_session_id;
    END IF;
    
    -- Calculate duration in seconds
    calculated_duration := EXTRACT(EPOCH FROM (NOW() - session_record.started_at))::INTEGER;
    
    -- Determine final status
    IF p_error_message IS NOT NULL THEN
        final_status := 'error';
    ELSIF calculated_duration >= 900 THEN
        final_status := 'timeout';
    ELSE
        final_status := 'completed';
    END IF;
    
    -- Update the session
    UPDATE avatar_sessions 
    SET 
        ended_at = NOW(),
        duration_seconds = calculated_duration,
        status = final_status,
        error_message = p_error_message,
        updated_at = NOW()
    WHERE heygen_session_id = p_heygen_session_id
    RETURNING * INTO session_record;
    
    -- Update user quota
    PERFORM update_quota_usage(session_record.user_id, calculated_duration);
    
    RETURN session_record;
END;
$$ LANGUAGE plpgsql;

-- Function to get active sessions for a user
CREATE OR REPLACE FUNCTION get_user_active_sessions(p_user_id UUID)
RETURNS SETOF avatar_sessions AS $$
BEGIN
    RETURN QUERY
    SELECT * FROM avatar_sessions
    WHERE user_id = p_user_id 
    AND status = 'active'
    ORDER BY started_at DESC;
END;
$$ LANGUAGE plpgsql;

-- Function to cleanup old inactive sessions (optional maintenance)
CREATE OR REPLACE FUNCTION cleanup_orphaned_sessions()
RETURNS INTEGER AS $$
DECLARE
    cleanup_count INTEGER;
BEGIN
    -- End sessions that have been active for more than 25 minutes (5 min grace period)
    UPDATE avatar_sessions 
    SET 
        ended_at = NOW(),
        duration_seconds = EXTRACT(EPOCH FROM (NOW() - started_at))::INTEGER,
        status = 'timeout',
        error_message = 'Session cleanup - exceeded maximum duration',
        updated_at = NOW()
    WHERE status = 'active' 
    AND started_at < NOW() - INTERVAL '25 minutes';
    
    GET DIAGNOSTICS cleanup_count = ROW_COUNT;
    
    -- Update quotas for cleaned up sessions
    UPDATE user_avatar_quotas 
    SET 
        total_seconds_used = (
            SELECT COALESCE(SUM(duration_seconds), 0)
            FROM avatar_sessions 
            WHERE avatar_sessions.user_id = user_avatar_quotas.user_id
            AND status IN ('completed', 'timeout', 'error')
            AND duration_seconds IS NOT NULL
        ),
        quota_exhausted = (
            SELECT COALESCE(SUM(duration_seconds), 0) >= 900
            FROM avatar_sessions 
            WHERE avatar_sessions.user_id = user_avatar_quotas.user_id
            AND status IN ('completed', 'timeout', 'error')
            AND duration_seconds IS NOT NULL
        ),
        updated_at = NOW()
    WHERE user_id IN (
        SELECT DISTINCT user_id 
        FROM avatar_sessions 
        WHERE status = 'timeout' 
        AND updated_at >= NOW() - INTERVAL '1 minute'
    );
    
    RETURN cleanup_count;
END;
$$ LANGUAGE plpgsql;

-- Add comments for documentation
COMMENT ON TABLE avatar_sessions IS 'HeyGen avatar streaming sessions with duration tracking';
COMMENT ON COLUMN avatar_sessions.user_id IS 'Reference to user who created the session';
COMMENT ON COLUMN avatar_sessions.heygen_session_id IS 'HeyGen SDK session ID (unique)';
COMMENT ON COLUMN avatar_sessions.started_at IS 'When session was created';
COMMENT ON COLUMN avatar_sessions.ended_at IS 'When session was ended (NULL for active)';
COMMENT ON COLUMN avatar_sessions.duration_seconds IS 'Total session duration in seconds';
COMMENT ON COLUMN avatar_sessions.status IS 'Session status (active, completed, error, timeout)';
COMMENT ON COLUMN avatar_sessions.avatar_name IS 'HeyGen avatar name used';

-- Verify table was created successfully
SELECT 
    'Avatar sessions table created successfully' as status,
    COUNT(*) as total_sessions
FROM avatar_sessions;-- =====================================================================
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
