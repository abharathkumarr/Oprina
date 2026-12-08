# Oprina Comprehensive Test Suite Plan

**Prepared:** 2026-11-30

**Purpose:** Define every test required to verify Oprina as a complete, secure, reliable, and performant product. This plan covers unit, component, API, integration, end-to-end, security, resilience, data-integrity, deployment, and benchmark testing.

The current repository has useful starting points, but the test estate is incomplete:

- `oprina/tests/unit/test_gmail_tools.py` and `test_calendar_tools.py` cover some agent tools.
- `oprina/eval/test_eval.py` uses ADK AgentEvaluator scenarios.
- Backend scripts exist for Supabase auth, OAuth, and database audit, but many are interactive/manual scripts rather than repeatable automated pytest tests.
- The frontend has no established component or browser test framework in `package.json`.
- There is no dedicated benchmark suite or CI test matrix.
- Existing tests use live configuration and real services in places and need isolation from production resources.

## 1. Test Strategy and Principles

### 1.1 Testing levels

1. **Unit tests** verify one function, React component, Pydantic model, repository method, or agent tool in isolation.
2. **Component/API tests** verify FastAPI endpoints and frontend components with mocked or emulated dependencies.
3. **Integration tests** verify two or more real project components together.
4. **Contract tests** verify stable schemas across FastAPI, React, Vertex, Gmail, Calendar, Supabase, HeyGen, and Resend boundaries.
5. **End-to-end tests** exercise complete browser workflows with controlled external services.
6. **Benchmark tests** measure latency, throughput, memory, queueing, and resource behavior.
7. **Security and negative tests** attempt unauthorized access, malformed input, expired credentials, quota abuse, and destructive operations.
8. **Deployment tests** verify configuration, migrations, container startup, health, and smoke behavior.

### 1.2 Test isolation rules

- Never use real user Gmail, Calendar, Supabase, Vertex, HeyGen, or Resend production accounts in automated tests.
- Use test projects, test tenants, fake servers, mocks, and disposable database state.
- Generate unique IDs and clean every record created during a test.
- Never assert against a specific hard-coded production or demo user ID.
- Mock external APIs below integration boundaries unless the test is explicitly labeled an external-system contract test.
- Run destructive, account-deletion, and OAuth tests only against disposable users.
- Store secrets through test environment variables or a secret manager, never in source code or fixtures.
- Tag slow and live tests separately so normal CI does not require external credentials.

### 1.3 Recommended frameworks

- **Python backend and agents:** pytest, pytest-asyncio, pytest-benchmark, Hypothesis, respx/httpx MockTransport, FastAPI TestClient or ASGITransport.
- **Frontend:** Vitest, React Testing Library, Mock Service Worker (MSW), Playwright, and Axe for accessibility.
- **Database:** disposable Supabase/PostgreSQL instance or Docker PostgreSQL with migration fixtures.
- **Load testing:** k6 or Locust for API tests; pytest-benchmark or pyperf for in-process benchmarks.
- **Contract testing:** Pydantic schema tests plus OpenAPI snapshot generation.
- **CI:** split unit, integration, browser, benchmark, and external-contract suites with separate jobs and artifacts.

### 1.4 Required fixtures

Create shared fixtures for:

- valid and expired Supabase JWTs;
- Supabase Auth users;
- backend and Supabase test clients;
- test users with and without profiles;
- active, ended, deleted, and orphaned sessions;
- messages in voice and text formats;
- Gmail tokens for connected/disconnected/expired states;
- Calendar tokens for connected/disconnected/expired states;
- mock Gmail and Calendar API services;
- mock Vertex event streams;
- mock STT and TTS responses;
- mock HeyGen token/session responses;
- mock Resend responses;
- known event, email, attachment, label, draft, and thread fixtures;
- frontend Supabase session state;
- browser permission and MediaRecorder mocks;
- timezone and daylight-saving fixtures.

## 2. Existing Test Coverage and Gaps

### 2.1 Existing tests to preserve

- Gmail list, get, search, send, reply, read, archive, delete, AI processing, and confirmation tool tests.
- Calendar create, list, update, and delete tool tests.
- Gmail and Calendar agent-behavior tests.
- ADK email, calendar, and cross-agent evaluation scenarios.
- Backend database audit script.
- Backend Supabase authentication smoke scripts.
- Backend OAuth integration smoke scripts.

### 2.2 Tests to replace or convert

- Convert interactive authentication scripts into fully automated pytest tests.
- Remove hard-coded user IDs and live token prompts.
- Convert database audit prints into assertions and cleanup-aware tests.
- Replace sample/demo rows as the default test baseline.
- Replace broad script exit codes with test names and failure diagnostics.
- Separate live external-contract tests from normal unit/CI suites.

### 2.3 Major coverage gaps

- FastAPI endpoint behavior and status codes.
- Repository CRUD and ownership behavior.
- Supabase JWT validation negative cases.
- Voice pipeline end-to-end behavior.
- Vertex event parsing and session lifecycle.
- OAuth callback, state, token refresh, and encryption.
- Avatar quotas, session ending, races, and orphan cleanup.
- Frontend components, routing, and protected routes.
- Browser microphone and audio playback behavior.
- Security, authorization, CORS, secrets, and account deletion.
- Database migrations, triggers, constraints, and RLS.
- Edge Function behavior.
- Deployment health and startup/shutdown.
- Benchmarks and load testing.
- Accessibility and responsive UI behavior.

## 3. Unit Test Inventory

## 3.1 Configuration and application startup

| ID | Test | Description |
|---|---|---|
| U-CONF-001 | Development environment file selection | Verify development settings resolve `.env` while no production variable exists. |
| U-CONF-002 | Production environment selection | Verify production mode uses environment variables and no local `.env`. |
| U-CONF-003 | Default settings | Verify safe defaults for host, port, environment, debug, languages, voices, and intervals. |
| U-CONF-004 | CORS origin parsing | Verify comma-separated CORS origins are trimmed and normalized. |
| U-CONF-005 | Empty CORS list | Verify an empty CORS setting does not generate invalid wildcard configuration. |
| U-CONF-006 | OAuth configured flag | Verify it is true only when both client ID and secret exist. |
| U-CONF-007 | Frontend URL derived properties | Verify settings page, dashboard, and login URLs are constructed correctly. |
| U-CONF-008 | Missing Google project | Verify voice/Vertex capability status reports unavailable configuration. |
| U-CONF-009 | Missing Supabase credentials | Verify database initialization fails with a clear configuration error. |
| U-CONF-010 | Missing HeyGen credentials | Verify avatar token creation reports configuration failure rather than a generic server error. |
| U-CONF-011 | Invalid access-token lifetime | Verify invalid or non-numeric values are rejected or normalized safely. |
| U-CONF-012 | Negative rate-limit value | Verify invalid limits cannot disable or bypass protection. |
| U-CONF-013 | Settings singleton | Verify `get_settings()` reuses one settings instance. |
| U-CONF-014 | Extra environment keys | Verify extra keys do not break settings unless a security rule rejects unknown values. |
| U-CONF-015 | Secrets not exposed | Verify secret fields are excluded from public configuration and health responses. |

## 3.2 FastAPI exception and application behavior

| ID | Test | Description |
|---|---|---|
| U-APP-001 | HTTP exception format | Verify HTTPException responses use the expected `detail` format. |
| U-APP-002 | ValueError format | Verify validation exceptions return a 400-style validation payload. |
| U-APP-003 | Unexpected exception format | Verify an exception response has the expected production-safe shape. |
| U-APP-004 | Exception details redacted | Verify exception stack and internal paths are not returned in production. |
| U-APP-005 | CORS preflight allowed origin | Verify preflight succeeds for a configured origin. |
| U-APP-006 | CORS preflight denied origin | Verify a non-configured origin is denied or not granted CORS headers. |
| U-APP-007 | Root endpoint status | Verify name, version, status, docs URLs, and service capability fields. |
| U-APP-008 | Ping endpoint | Verify `/ping` returns status and a numeric timestamp. |
| U-APP-009 | OpenAPI schema availability | Verify `/openapi.json`, `/docs`, and `/redoc` are generated. |
| U-APP-010 | Startup background service enabled | Verify startup invokes the service only when enabled. |
| U-APP-011 | Startup background service disabled | Verify startup skips the service cleanly. |
| U-APP-012 | Startup integration failure | Verify OAuth/Vertex configuration failure is logged and does not corrupt app startup. |
| U-APP-013 | Shutdown cleanup | Verify background tasks stop during application shutdown. |

## 3.3 Authentication utilities

| ID | Test | Description |
|---|---|---|
| U-AUTH-001 | Valid Supabase token | Verify a valid token is mapped to the expected user ID and profile. |
| U-AUTH-002 | Missing bearer token | Verify protected endpoints return 401. |
| U-AUTH-003 | Malformed bearer token | Verify malformed tokens return 401 rather than 500. |
| U-AUTH-004 | Expired Supabase token | Verify expired tokens are rejected. |
| U-AUTH-005 | Invalid signature | Verify tokens signed by another secret are rejected. |
| U-AUTH-006 | Wrong audience | Verify a JWT for an unrelated service/audience is rejected if audience validation is configured. |
| U-AUTH-007 | Missing subject | Verify token payload without `sub` is rejected. |
| U-AUTH-008 | Missing email | Verify token payload without email is rejected unless the Supabase Auth response supplies it. |
| U-AUTH-009 | Manual JWT fallback | Verify manual validation works only when the JWT secret is configured. |
| U-AUTH-010 | Manual JWT fallback invalid | Verify invalid fallback tokens are rejected. |
| U-AUTH-011 | Supabase client unavailable | Verify validation produces authentication failure, not a null dereference. |
| U-AUTH-012 | Supabase Auth API failure | Verify a fallback or clear error is used for API outage. |
| U-AUTH-013 | Profile metadata extraction | Verify full name, preferred name, avatar, work type, preferences, and verification are mapped. |
| U-AUTH-014 | Missing user metadata | Verify minimal profile values are returned safely. |
| U-AUTH-015 | Optional authentication absent | Verify optional-auth dependencies allow anonymous calls where intended. |
| U-AUTH-016 | Optional authentication valid | Verify optional-auth dependencies enrich identity for valid tokens. |
| U-AUTH-017 | Optional authentication invalid | Verify optional authentication does not grant elevated identity from malformed tokens. |
| U-AUTH-018 | Legacy JWT valid | Verify legacy application JWT behavior remains compatible if supported. |
| U-AUTH-019 | Legacy JWT invalid | Verify legacy JWT cannot be mistaken for a Supabase user. |
| U-AUTH-020 | Account inactive | Verify inactive/deactivated backend users are rejected. |

## 3.4 Encryption utilities

| ID | Test | Description |
|---|---|---|
| U-ENC-001 | Encrypt/decrypt access token | Verify a round trip returns the original token. |
| U-ENC-002 | Encrypt/decrypt refresh token | Verify refresh-token round trips preserve exact values. |
| U-ENC-003 | Empty token | Verify empty token handling is intentional and safe. |
| U-ENC-004 | Missing encryption key | Verify initialization reports configuration failure. |
| U-ENC-005 | Invalid encryption key | Verify malformed key material is rejected. |
| U-ENC-006 | Ciphertext differs | Verify encrypting the same plaintext twice produces non-plaintext-safe ciphertext where the implementation specifies. |
| U-ENC-007 | Tampered ciphertext | Verify tampered ciphertext is rejected. |
| U-ENC-008 | Wrong encryption key | Verify decrypting with another key fails safely. |
| U-ENC-009 | Unicode token | Verify international characters remain intact. |
| U-ENC-010 | Token logging redaction | Verify plaintext and ciphertext are excluded from normal logs. |

## 3.5 User repository

| ID | Test | Description |
|---|---|---|
| U-USER-REPO-001 | Create user | Verify a user is inserted with normalized fields and timestamps. |
| U-USER-REPO-002 | Duplicate email | Verify duplicate email insertion returns or maps to a duplicate record error. |
| U-USER-REPO-003 | Get user by ID | Verify the user record is returned by UUID. |
| U-USER-REPO-004 | Get missing user | Verify missing ID returns `None` or a repository-specific not-found result. |
| U-USER-REPO-005 | Get user by email | Verify exact email lookup is case-managed consistently. |
| U-USER-REPO-006 | Update user | Verify supplied fields update and timestamps change. |
| U-USER-REPO-007 | Update missing user | Verify missing user update fails predictably. |
| U-USER-REPO-008 | Delete user | Verify deletion and associated cascade behavior. |
| U-USER-REPO-009 | Deactivate user | Verify active flag is false and profile remains recoverable. |
| U-USER-REPO-010 | Reactivate user | Verify reactivation resets active status if supported. |
| U-USER-REPO-011 | Change password hash | Verify the password hash field changes and plaintext is never stored. |
| U-USER-REPO-012 | Update preferences | Verify JSON preferences merge/update correctly. |
| U-USER-REPO-013 | Update profile | Verify profile fields update without replacing unrelated OAuth fields. |
| U-USER-REPO-014 | Update last login/activity | Verify activity timestamps update. |
| U-USER-REPO-015 | List users pagination | Verify limit and offset return stable subsets. |
| U-USER-REPO-016 | List users negative limit | Verify invalid pagination is rejected. |
| U-USER-REPO-017 | Serialize datetimes | Verify datetimes serialize consistently for database insertion. |
| U-USER-REPO-018 | Handle Supabase single response | Verify single and multi-row response extraction. |
| U-USER-REPO-019 | Database response failure | Verify repository exceptions include useful context but not secrets. |
| U-USER-REPO-020 | Concurrent profile updates | Verify concurrent updates do not erase unrelated fields unexpectedly. |

## 3.6 Session repository

| ID | Test | Description |
|---|---|---|
| U-SESS-REPO-001 | Create session | Verify status, title, and timestamps are initialized. |
| U-SESS-REPO-002 | Create for missing user | Verify foreign-key/ownership failure is handled. |
| U-SESS-REPO-003 | Get session by ID | Verify correct session record is returned. |
| U-SESS-REPO-004 | Get missing session | Verify missing ID returns `None`. |
| U-SESS-REPO-005 | Get user sessions active only | Verify only active sessions are returned. |
| U-SESS-REPO-006 | Get user sessions including ended | Verify inactive sessions are available when requested. |
| U-SESS-REPO-007 | Session ordering | Verify sessions sort by last activity descending. |
| U-SESS-REPO-008 | Update last activity | Verify timestamps update. |
| U-SESS-REPO-009 | Update Vertex link | Verify Vertex session ID is linked. |
| U-SESS-REPO-010 | Remove/clear Vertex link | Verify safe behavior if integration is unavailable. |
| U-SESS-REPO-011 | Update title valid | Verify title updates. |
| U-SESS-REPO-012 | Update title empty | Verify empty title is rejected. |
| U-SESS-REPO-013 | Update title too long | Verify title limits are enforced consistently with API and UI. |
| U-SESS-REPO-014 | Auto title short message | Verify a short first message becomes a clean title. |
| U-SESS-REPO-015 | Auto title long message | Verify title truncates to 15–20 characters if that remains the product requirement. |
| U-SESS-REPO-016 | Auto title punctuation | Verify greeting and punctuation patterns are removed. |
| U-SESS-REPO-017 | Auto title empty | Verify empty content returns `New Chat`. |
| U-SESS-REPO-018 | End active session | Verify status becomes ended and timestamp updates. |
| U-SESS-REPO-019 | End already ended session | Verify idempotent or explicit not-active behavior. |
| U-SESS-REPO-020 | Delete session | Verify status is deleted and child messages follow the intended policy. |
| U-SESS-REPO-021 | Cross-user session access repository | Verify repository calls do not silently expose sessions from another user. |
| U-SESS-REPO-022 | Concurrent session title updates | Verify latest valid update behavior is predictable. |

## 3.7 Message repository

| ID | Test | Description |
|---|---|---|
| U-MSG-REPO-001 | Create text message | Verify role, content, type, and timestamps. |
| U-MSG-REPO-002 | Create voice message | Verify voice metadata and `voice` type. |
| U-MSG-REPO-003 | Missing session ID | Verify required field validation. |
| U-MSG-REPO-004 | Missing user ID | Verify required field validation. |
| U-MSG-REPO-005 | Missing content | Verify empty/null content handling. |
| U-MSG-REPO-006 | Invalid role | Verify roles outside `user` and `assistant` are rejected. |
| U-MSG-REPO-007 | Invalid message type | Verify only text/voice is accepted. |
| U-MSG-REPO-008 | Auto message index | Verify database trigger assigns a sequential index. |
| U-MSG-REPO-009 | Concurrent message insertion | Verify no duplicate or skipped indexes under concurrent writes. |
| U-MSG-REPO-010 | Get chronological messages | Verify ascending message index. |
| U-MSG-REPO-011 | Get latest messages | Verify descending retrieval reverses back to chronological UI order. |
| U-MSG-REPO-012 | Get conversation history limit | Verify limit is applied. |
| U-MSG-REPO-013 | Get by role | Verify only user or assistant records are returned. |
| U-MSG-REPO-014 | Get voice messages | Verify only voice source records are returned. |
| U-MSG-REPO-015 | Count session messages | Verify count accuracy. |
| U-MSG-REPO-016 | Count empty session | Verify zero count. |
| U-MSG-REPO-017 | Delete/cascade session messages | Verify intended cascade behavior. |
| U-MSG-REPO-018 | Cross-user message access | Verify IDs cannot expose another user's messages. |
| U-MSG-REPO-019 | Voice metadata update | Verify STT metadata updates the correct message. |
| U-MSG-REPO-020 | Unicode and multiline content | Verify content survives serialization. |

## 3.8 Avatar repository and service

| ID | Test | Description |
|---|---|---|
| U-AV-REPO-001 | Get or create quota | Verify a missing quota record is initialized at zero. |
| U-AV-REPO-002 | Existing quota lookup | Verify existing usage is returned. |
| U-AV-REPO-003 | Update quota usage | Verify cumulative seconds increase. |
| U-AV-REPO-004 | Quota max boundary | Verify exactly 900 seconds is exhausted if 15 minutes is canonical. |
| U-AV-REPO-005 | Quota overage | Verify cumulative usage never exceeds the max or is clamped. |
| U-AV-REPO-006 | Negative session duration | Verify negative duration is rejected. |
| U-AV-REPO-007 | Create avatar session | Verify active session and timestamps. |
| U-AV-REPO-008 | Duplicate HeyGen session ID | Verify duplicate IDs are rejected. |
| U-AV-REPO-009 | Get session by HeyGen ID | Verify correct session record is returned. |
| U-AV-REPO-010 | End avatar session | Verify status, duration, and quota usage are calculated. |
| U-AV-REPO-011 | End missing session | Verify `SESSION_NOT_FOUND`. |
| U-AV-REPO-012 | End already ended session | Verify explicit not-active behavior. |
| U-AV-REPO-013 | Active-session list | Verify only active sessions for the user are returned. |
| U-AV-REPO-014 | All-session history | Verify recent sessions and limit behavior. |
| U-AV-REPO-015 | Orphan cleanup | Verify sessions older than the grace period become timeout records. |
| U-AV-REPO-016 | Cleanup quota recomputation | Verify orphan cleanup updates quota exactly once. |
| U-AV-SVC-001 | Quota available | Verify session creation is allowed. |
| U-AV-SVC-002 | Quota exhausted | Verify session creation is denied. |
| U-AV-SVC-003 | Missing HeyGen ID | Verify validation error. |
| U-AV-SVC-004 | Missing avatar name | Verify default avatar name is used. |
| U-AV-SVC-005 | Session already exists | Verify duplicate session is not started twice. |
| U-AV-SVC-006 | Session creation failure | Verify failure result is returned safely. |
| U-AV-SVC-007 | End session success | Verify duration/quota response. |
| U-AV-SVC-008 | End session missing | Verify not-found result. |
| U-AV-SVC-009 | End session with error | Verify error status and message. |
| U-AV-SVC-010 | Session duration status | Verify remaining time and timeout-approaching behavior. |
| U-AV-SVC-011 | Cross-user end attempt | Verify one user cannot end another user's session. |
| U-AV-SVC-012 | Concurrent end calls | Verify duration and quota update exactly once. |

## 3.9 OAuth service

| ID | Test | Description |
|---|---|---|
| U-OAUTH-001 | Gmail authorization URL | Verify required Gmail scopes and redirect state. |
| U-OAUTH-002 | Calendar authorization URL | Verify required Calendar scopes and redirect state. |
| U-OAUTH-003 | Google login URL | Verify authentication-only scope and purpose. |
| U-OAUTH-004 | Google signup URL | Verify consent and purpose. |
| U-OAUTH-005 | Invalid purpose state | Verify unknown state purpose is rejected. |
| U-OAUTH-006 | Forged state | Verify an unrecognized or unauthenticated state cannot attach tokens to a user. |
| U-OAUTH-007 | Missing OAuth code | Verify callback rejects missing code. |
| U-OAUTH-008 | Missing state | Verify callback rejects missing state. |
| U-OAUTH-009 | OAuth denial | Verify callback redirects with an error state safely. |
| U-OAUTH-010 | Token exchange success | Verify access/refresh tokens and expiry are parsed. |
| U-OAUTH-011 | Token exchange failure | Verify provider error becomes `OAuthError`. |
| U-OAUTH-012 | Gmail callback stores encrypted tokens | Verify no plaintext token is saved in JSON. |
| U-OAUTH-013 | Calendar callback stores encrypted tokens | Verify no plaintext calendar token is saved. |
| U-OAUTH-014 | Gmail disconnect | Verify Gmail token JSON is removed and status becomes disconnected. |
| U-OAUTH-015 | Calendar disconnect | Verify Calendar token JSON is removed. |
| U-OAUTH-016 | Invalid disconnect service | Verify unsupported service is rejected. |
| U-OAUTH-017 | Connection status both connected | Verify connected state and emails. |
| U-OAUTH-018 | Connection status neither connected | Verify false status for both. |
| U-OAUTH-019 | Expired token status | Verify expiry is accurately reported. |
| U-OAUTH-020 | Refresh access token success | Verify encrypted refresh and access values update. |
| U-OAUTH-021 | Refresh without refresh token | Verify no refresh attempt is made and a clear error appears. |
| U-OAUTH-022 | Refresh provider denial | Verify disconnected/expired state is handled predictably. |
| U-OAUTH-023 | OAuth callback for wrong action | Verify state-purpose and callback purpose cannot be mismatched. |
| U-OAUTH-024 | OAuth redirect allowlist | Verify redirects stay within configured frontend URLs. |

## 3.10 AgentService

| ID | Test | Description |
|---|---|---|
| U-AGENT-SVC-001 | Create agent session success | Verify Vertex ID is returned and linked. |
| U-AGENT-SVC-002 | Create agent session Vertex failure | Verify local database session is still successful. |
| U-AGENT-SVC-003 | Send message success | Verify user and assistant messages are persisted. |
| U-AGENT-SVC-004 | Send with missing Vertex session | Verify `AgentError`/clear response. |
| U-AGENT-SVC-005 | Send with missing database session | Verify no agent call occurs. |
| U-AGENT-SVC-006 | Send first message title | Verify title generation occurs once. |
| U-AGENT-SVC-007 | Send title failure | Verify title failure does not discard agent response. |
| U-AGENT-SVC-008 | Assistant persistence failure | Verify exception or partial-state behavior is explicit. |
| U-AGENT-SVC-009 | Stream yields user message | Verify initial event shape. |
| U-AGENT-SVC-010 | Stream yields response chunks | Verify chunk event shape and order. |
| U-AGENT-SVC-011 | Stream completion persists full response | Verify chunks are combined once and stored. |
| U-AGENT-SVC-012 | Stream no response | Verify no empty assistant message is stored. |
| U-AGENT-SVC-013 | Stream missing session | Verify error event instead of hang. |
| U-AGENT-SVC-014 | Stream provider failure | Verify error event and session activity behavior. |
| U-AGENT-SVC-015 | User session list | Verify only repository sessions are returned. |
| U-AGENT-SVC-016 | Conversation history | Verify message repository history is returned. |
| U-AGENT-SVC-017 | Cross-user conversation request | Verify session ownership is enforced. |
| U-AGENT-SVC-018 | Concurrent send on same session | Verify message indexes and response order remain coherent. |

## 3.11 VertexAgentClient

| ID | Test | Description |
|---|---|---|
| U-VERTEX-001 | Initialize with resource ID | Verify `agent_engines.get` is called once. |
| U-VERTEX-002 | Initialize missing resource ID | Verify clear configuration error. |
| U-VERTEX-003 | Initialize provider failure | Verify exception is surfaced. |
| U-VERTEX-004 | Create session success | Verify Vertex and user ID fields. |
| U-VERTEX-005 | Initial state update success | Verify user, backend URL, and connection states are set. |
| U-VERTEX-006 | Initial state update unsupported | Verify fallback continues cleanly. |
| U-VERTEX-007 | Create session provider failure | Verify exception. |
| U-VERTEX-008 | Send message single event | Verify response text extraction. |
| U-VERTEX-009 | Send message multiple events | Verify event parts combine exactly once. |
| U-VERTEX-010 | Send message no events | Verify empty response handling. |
| U-VERTEX-011 | Send message malformed event | Verify malformed event is safely ignored or reported. |
| U-VERTEX-012 | Stream event yield | Verify stream yields event metadata and content. |
| U-VERTEX-013 | Stream provider failure | Verify exception/termination behavior. |
| U-VERTEX-014 | Extract text string event | Verify string event conversion. |
| U-VERTEX-015 | Extract text dictionary content | Verify common `content` shapes are handled. |
| U-VERTEX-016 | Extract text nested parts | Verify Gemini/ADK content parts are handled. |
| U-VERTEX-017 | Duplicate event text | Verify the final response does not repeat text. |
| U-VERTEX-018 | Voice optimization success | Verify text is condensed or formatted appropriately. |
| U-VERTEX-019 | Voice optimization provider failure | Verify original text is used as fallback. |
| U-VERTEX-020 | Voice optimization disabled | Verify original text remains unchanged if configured. |

## 3.12 Speech integrations

| ID | Test | Description |
|---|---|---|
| U-STT-001 | WebM encoding mapping | Verify WebM maps to `WEBM_OPUS`. |
| U-STT-002 | Ogg encoding mapping | Verify Ogg maps to `OGG_OPUS`. |
| U-STT-003 | MP3/WAV/FLAC mapping | Verify format mappings are correct. |
| U-STT-004 | Unsupported format mapping | Verify safe fallback. |
| U-STT-005 | Empty audio | Verify validation failure. |
| U-STT-006 | Oversized audio | Verify 10 MB limit is enforced. |
| U-STT-007 | Successful Google STT response | Verify transcript, confidence, language, and service fields. |
| U-STT-008 | No recognition results | Verify success with empty transcript or no-speech result. |
| U-STT-009 | Google STT unavailable | Verify fallback result is distinct and safely reported. |
| U-STT-010 | Google STT timeout | Verify timeout becomes a failed transcription. |
| U-STT-011 | Thread executor cleanup | Verify executor resources shut down cleanly. |
| U-TTS-001 | Successful synthesis | Verify MP3 base64, size, voice, rate, and service fields. |
| U-TTS-002 | Empty text | Verify validation failure. |
| U-TTS-003 | Oversized text | Verify 5000-character limit. |
| U-TTS-004 | Speaking-rate minimum | Verify rates below 0.25 are clamped or rejected. |
| U-TTS-005 | Speaking-rate maximum | Verify rates above 4.0 are clamped or rejected. |
| U-TTS-006 | TTS unavailable | Verify empty/fallback audio is returned and logged. |
| U-TTS-007 | TTS provider timeout | Verify failure response. |
| U-TTS-008 | Unicode text synthesis | Verify Unicode survives provider request and base64 output. |
| U-TTS-009 | SSML-like text | Verify plain text is not unexpectedly interpreted or leaked. |

## 3.13 Voice service

| ID | Test | Description |
|---|---|---|
| U-VOICE-SVC-001 | Complete voice success | Verify transcript, agent response, optional audio, and persisted messages. |
| U-VOICE-SVC-002 | No-speech transcript | Verify stage is transcription and no agent call occurs. |
| U-VOICE-SVC-003 | STT failure | Verify stage and error are returned. |
| U-VOICE-SVC-004 | Agent failure | Verify stage is agent processing. |
| U-VOICE-SVC-005 | Empty agent response | Verify failure rather than TTS of empty text. |
| U-VOICE-SVC-006 | TTS failure | Verify text response still succeeds with no audio. |
| U-VOICE-SVC-007 | TTS disabled | Verify no synthesis call occurs. |
| U-VOICE-SVC-008 | First voice title | Verify title generation after the first user message. |
| U-VOICE-SVC-009 | Voice metadata | Verify transcript confidence, service, and synthesis metadata update the message. |
| U-VOICE-SVC-010 | Metadata update failure | Verify voice processing still succeeds. |
| U-VOICE-SVC-011 | Transcript-only success | Verify no agent/TTS call. |
| U-VOICE-SVC-012 | Synthesis-only success | Verify no STT/agent call. |
| U-VOICE-SVC-013 | Speaking-rate propagation | Verify requested rate reaches TTS. |
| U-VOICE-SVC-014 | Processing-time/diagnostic data | Verify timing fields are stable and non-sensitive. |

## 3.14 Background token service

| ID | Test | Description |
|---|---|---|
| U-BGT-001 | Disabled service | Verify no thread or schedule entries start. |
| U-BGT-002 | Enabled service | Verify refresh and cleanup jobs are scheduled. |
| U-BGT-003 | Duplicate start | Verify start is idempotent. |
| U-BGT-004 | Stop before start | Verify stop is safe. |
| U-BGT-005 | Stop running thread | Verify running state and schedule clear. |
| U-BGT-006 | Expiring Gmail token | Verify refresh is triggered. |
| U-BGT-007 | Expiring Calendar token | Verify refresh is triggered. |
| U-BGT-008 | Future non-expiring token | Verify no refresh call. |
| U-BGT-009 | Missing expiry | Verify missing expiry is handled as unknown/refresh-required. |
| U-BGT-010 | Refresh success statistics | Verify counters and last-run data update. |
| U-BGT-011 | Refresh failure statistics | Verify failures are counted and error details retain no secrets. |
| U-BGT-012 | Cleanup expired tokens | Verify expired fields are cleaned according to policy. |
| U-BGT-013 | Scheduler loop exception | Verify loop remains alive after one job error. |
| U-BGT-014 | Get service singleton | Verify same instance is returned. |
| U-BGT-015 | Process shutdown | Verify no dangling thread. |

## 3.15 Gmail tool unit tests

Expand existing tests with:

| ID | Test | Description |
|---|---|---|
| U-GMAIL-001 | List success | Verify summaries, index mapping, and session state. |
| U-GMAIL-002 | List no service | Verify setup guidance. |
| U-GMAIL-003 | List no messages | Verify empty state and cleared result caches. |
| U-GMAIL-004 | List provider exception | Verify clear error and no stale state. |
| U-GMAIL-005 | List max-results zero | Verify no invalid API call or clear validation. |
| U-GMAIL-006 | List negative max-results | Verify negative input rejection. |
| U-GMAIL-007 | Search success | Verify query passed to Gmail search. |
| U-GMAIL-008 | Search no results | Verify an empty result response. |
| U-GMAIL-009 | Search unsupported query syntax | Verify provider error handling. |
| U-GMAIL-010 | Get message by ID | Verify headers and decoded body. |
| U-GMAIL-011 | Get message missing ID | Verify validation/error. |
| U-GMAIL-012 | Get message provider 404 | Verify clear missing-message response. |
| U-GMAIL-013 | Resolve positional reference 1 | Verify first index maps to message ID. |
| U-GMAIL-014 | Resolve stale positional reference | Verify stale index cannot operate on a different/new thread. |
| U-GMAIL-015 | Resolve ambiguous reference | Verify clarification instead of guessing. |
| U-GMAIL-016 | Multipart HTML/plain body | Verify plain text is selected or HTML is safely stripped. |
| U-GMAIL-017 | Base64url decoding | Verify body encoding is decoded. |
| U-GMAIL-018 | Attachment metadata parsing | Verify filename, type, and size are extracted safely. |
| U-GMAIL-019 | Send success | Verify encoded MIME message and recipient. |
| U-GMAIL-020 | Send missing recipient | Verify validation. |
| U-GMAIL-021 | Send missing subject | Verify behavior/policy. |
| U-GMAIL-022 | Send missing body | Verify validation. |
| U-GMAIL-023 | Send malformed recipient | Verify email validation. |
| U-GMAIL-024 | Send provider failure | Verify clear error and pending-send state remains safe. |
| U-GMAIL-025 | Confirm and send approved | Verify send executes only after approval. |
| U-GMAIL-026 | Confirm and send rejected | Verify no send executes. |
| U-GMAIL-027 | Reply success | Verify thread and in-reply headers. |
| U-GMAIL-028 | Reply wrong/stale message | Verify stale or invalid ID handling. |
| U-GMAIL-029 | Confirm and reply approved | Verify reply sends only with approval. |
| U-GMAIL-030 | Confirm and reply rejected | Verify no reply executes. |
| U-GMAIL-031 | Generate email | Verify intent becomes subject/body state. |
| U-GMAIL-032 | Generate reply | Verify reply style and context. |
| U-GMAIL-033 | Summarize | Verify summary state and timestamps. |
| U-GMAIL-034 | Sentiment analysis | Verify sentiment output/state. |
| U-GMAIL-035 | Extract action items | Verify action items/state. |
| U-GMAIL-036 | Create draft | Verify draft payload. |
| U-GMAIL-037 | List drafts | Verify draft summaries. |
| U-GMAIL-038 | Send draft success | Verify draft ID. |
| U-GMAIL-039 | Send missing draft | Verify not-found behavior. |
| U-GMAIL-040 | Delete draft | Verify draft deletion state. |
| U-GMAIL-041 | List labels | Verify labels. |
| U-GMAIL-042 | Create duplicate label | Verify provider duplicate handling. |
| U-GMAIL-043 | Apply label | Verify message ID and label. |
| U-GMAIL-044 | Remove label | Verify label removal. |
| U-GMAIL-045 | Star/unstar | Verify state. |
| U-GMAIL-046 | Mark/unmark important | Verify state. |
| U-GMAIL-047 | Mark/unmark spam | Verify state. |
| U-GMAIL-048 | Mark read | Verify unread label removal. |
| U-GMAIL-049 | Archive | Verify archive label transition. |
| U-GMAIL-050 | Delete/trash | Verify trash operation. |
| U-GMAIL-051 | Get thread | Verify thread grouping and message order. |
| U-GMAIL-052 | Modify thread | Verify add/remove labels. |
| U-GMAIL-053 | List attachments | Verify filenames and metadata. |
| U-GMAIL-054 | Get profile | Verify profile and counters. |
| U-GMAIL-055 | Tool context missing | Verify clear `tool_context` failure. |
| U-GMAIL-056 | Tool context missing state | Verify no hidden-state exception. |
| U-GMAIL-057 | Service unavailable | Verify setup guidance for each service-backed operation. |
| U-GMAIL-058 | Token expired | Verify credential refresh or re-auth guidance. |
| U-GMAIL-059 | Token revoked | Verify clear disconnected state. |
| U-GMAIL-060 | Provider timeout | Verify clear timeout handling. |
| U-GMAIL-061 | Provider 429 | Verify retry/rate-limit behavior. |
| U-GMAIL-062 | Malicious HTML body | Verify HTML/script content is not executed or rendered unsafely. |
| U-GMAIL-063 | Oversized message body | Verify safe truncation/limits. |
| U-GMAIL-064 | Invalid non-UTF-8 data | Verify graceful decoding. |

## 3.16 Calendar tool unit tests

| ID | Test | Description |
|---|---|---|
| U-CAL-001 | Create event success | Verify calendar payload, timezone, and event state. |
| U-CAL-002 | Create missing summary | Verify validation. |
| U-CAL-003 | Create missing start/end | Verify validation. |
| U-CAL-004 | Create invalid datetime | Verify parser rejection. |
| U-CAL-005 | Create end before start | Verify rejection. |
| U-CAL-006 | Create end equal to start | Verify rejection or explicit zero-duration policy. |
| U-CAL-007 | Create named calendar | Verify `calendar_id` is honored. |
| U-CAL-008 | Create all-day event | Verify date-only behavior if supported. |
| U-CAL-009 | Create timezone | Verify calendar timezone settings. |
| U-CAL-010 | Create provider failure | Verify clear error. |
| U-CAL-011 | List today | Verify correct date range. |
| U-CAL-012 | List by date | Verify start date parsing. |
| U-CAL-013 | List date range | Verify `days` controls range. |
| U-CAL-014 | List negative/zero days | Verify default or rejection policy. |
| U-CAL-015 | List no events | Verify clear no-event response. |
| U-CAL-016 | List timezone conversion | Verify UTC API times convert to local display. |
| U-CAL-017 | List DST date | Verify daylight-saving boundaries. |
| U-CAL-018 | Update event success | Verify event fields update. |
| U-CAL-019 | Update missing event | Verify not-found behavior. |
| U-CAL-020 | Update only title/time/location | Verify partial update behavior. |
| U-CAL-021 | Update ambiguous summary | Verify disambiguation. |
| U-CAL-022 | Update stale summary | Verify no wrong-event update. |
| U-CAL-023 | Delete event success | Verify deletion state. |
| U-CAL-024 | Delete missing event | Verify not-found behavior. |
| U-CAL-025 | Delete ambiguous event | Verify clarification. |
| U-CAL-026 | Delete provider failure | Verify clear error. |
| U-CAL-027 | Find event by summary case-insensitive | Verify summary matching. |
| U-CAL-028 | Find event no match | Verify no false match. |
| U-CAL-029 | Parse ISO datetime | Verify valid ISO input. |
| U-CAL-030 | Parse natural date formats | Verify supported formats. |
| U-CAL-031 | Parse invalid date | Verify clear invalid format. |
| U-CAL-032 | Leap year date | Verify date parser. |
| U-CAL-033 | DST nonexistent time | Verify intentional handling. |
| U-CAL-034 | DST repeated time | Verify intentional handling. |
| U-CAL-035 | Timezone abbreviation mapping | Verify EST/EDT and other mappings. |
| U-CAL-036 | Local timezone fallback | Verify safe default. |
| U-CAL-037 | Calendar settings unavailable | Verify fallback timezone. |
| U-CAL-038 | Tool context missing | Verify clear failure. |
| U-CAL-039 | Token expired/revoked | Verify re-auth guidance. |
| U-CAL-040 | Provider 429/timeout | Verify retry/rate-limit handling. |

## 3.17 Shared agent utilities

| ID | Test | Description |
|---|---|---|
| U-COMMON-001 | Format timestamp | Verify known timezone/format output. |
| U-COMMON-002 | Safe nested lookup existing | Verify nested value is returned. |
| U-COMMON-003 | Safe nested lookup missing | Verify default is returned. |
| U-COMMON-004 | Truncate short string | Verify unchanged output. |
| U-COMMON-005 | Truncate long string | Verify suffix and max length. |
| U-COMMON-006 | Extract user info | Verify user ID/name/email state. |
| U-COMMON-007 | Validate tool context success | Verify valid context. |
| U-COMMON-008 | Validate tool context missing | Verify false/clear error. |
| U-COMMON-009 | Update agent activity | Verify state update. |
| U-COMMON-010 | Get user preferences existing | Verify preference map. |
| U-COMMON-011 | Get user preferences missing | Verify defaults. |
| U-COMMON-012 | Update preferences | Verify stored update. |
| U-COMMON-013 | Start workflow | Verify workflow ID and initial state. |
| U-COMMON-014 | Update workflow | Verify step history. |
| U-COMMON-015 | Update missing workflow | Verify explicit failure. |
| U-COMMON-016 | Get workflow data | Verify stored workflow. |
| U-COMMON-017 | Pass data between agents | Verify source/destination state keys. |
| U-COMMON-018 | Log tool execution success | Verify structured success log. |
| U-COMMON-019 | Log tool execution failure | Verify error log and no secrets. |

## 3.18 Cross-agent workflows

| ID | Test | Description |
|---|---|---|
| U-WORK-001 | Schedule meeting with invitation success | Verify availability, event, and email steps. |
| U-WORK-002 | Meeting preferred date | Verify preferred date drives event. |
| U-WORK-003 | Meeting next business day | Verify weekends are skipped. |
| U-WORK-004 | Meeting duration conversion | Verify start/end. |
| U-WORK-005 | Meeting attendee missing | Verify validation. |
| U-WORK-006 | Meeting subject missing | Verify validation. |
| U-WORK-007 | Meeting email send failure | Verify event remains but workflow reports partial completion. |
| U-WORK-008 | Meeting calendar failure | Verify email is not sent. |
| U-WORK-009 | Process email deadlines and schedule success | Verify email-to-calendar actions. |
| U-WORK-010 | No email deadlines | Verify no calendar events. |
| U-WORK-011 | Deadline ambiguity | Verify clarification. |
| U-WORK-012 | Coordinate reply and meeting success | Verify both operations and workflow state. |
| U-WORK-013 | Reply failure | Verify meeting state and partial result are clear. |
| U-WORK-014 | Meeting failure after reply | Verify no false complete status. |
| U-WORK-015 | Workflow missing tool context | Verify clear failure. |
| U-WORK-016 | Workflow concurrent execution | Verify separate workflow IDs/data do not mix. |

## 3.19 Frontend utility and data functions

| ID | Test | Description |
|---|---|---|
| U-FE-UTIL-001 | Static-avatar API primary avatar | Verify primary avatar is selected. |
| U-FE-UTIL-002 | Static-avatar fallback | Verify fallback when primary is unavailable. |
| U-FE-UTIL-003 | Static-avatar no avatars | Verify error. |
| U-FE-UTIL-004 | Preload image success | Verify resolved status. |
| U-FE-UTIL-005 | Preload image failure | Verify rejection/error. |
| U-FE-UTIL-006 | OAuth API auth header | Verify Supabase access token is sent. |
| U-FE-UTIL-007 | OAuth API missing token | Verify login-required error. |
| U-FE-UTIL-008 | OAuth API HTTP error | Verify status/detail is converted to a readable error. |
| U-FE-UTIL-009 | Email config base URL | Verify environment/development URL selection. |
| U-FE-UTIL-010 | Supabase client missing config | Verify clear startup exception. |
| U-FE-UTIL-011 | Environment variable type definitions | Verify required Vite variables are represented and used consistently. |

## 3.20 Frontend component unit tests

| ID | Test | Description |
|---|---|---|
| U-FE-COMP-001 | ProtectedRoute unauthenticated | Verify redirect to login. |
| U-FE-COMP-002 | ProtectedRoute loading | Verify loading UI. |
| U-FE-COMP-003 | ProtectedRoute authenticated | Verify child route renders. |
| U-FE-COMP-004 | AuthProvider initial session | Verify user/profile loading. |
| U-FE-COMP-005 | AuthProvider auth state change | Verify user state updates. |
| U-FE-COMP-006 | AuthProvider logout | Verify user/profile/local storage clearing. |
| U-FE-COMP-007 | AuthProvider welcome email once | Verify welcome email key prevents duplicate sends. |
| U-FE-COMP-008 | AuthProvider backend profile failure | Verify graceful null profile state. |
| U-FE-COMP-009 | ConversationDisplay user message | Verify text and timestamp. |
| U-FE-COMP-010 | ConversationDisplay assistant message | Verify text and role style. |
| U-FE-COMP-011 | ConversationDisplay empty | Verify empty-state behavior. |
| U-FE-COMP-012 | ConversationDisplay processing | Verify processing indicator. |
| U-FE-COMP-013 | Sidebar new chat | Verify callback. |
| U-FE-COMP-014 | Sidebar select session | Verify callback and active state. |
| U-FE-COMP-015 | Sidebar delete session | Verify delete callback. |
| U-FE-COMP-016 | Sidebar rename valid title | Verify update callback. |
| U-FE-COMP-017 | Sidebar rename empty title | Verify save is canceled/rejected. |
| U-FE-COMP-018 | Sidebar timestamp today | Verify time formatting. |
| U-FE-COMP-019 | Sidebar timestamp old date | Verify date formatting. |
| U-FE-COMP-020 | Sidebar collapsed state | Verify labels/icons adapt. |
| U-FE-COMP-021 | VoiceControls start | Verify start callback. |
| U-FE-COMP-022 | VoiceControls stop | Verify stop callback. |
| U-FE-COMP-023 | VoiceControls mute/unmute | Verify callback and icon state. |
| U-FE-COMP-024 | VoiceControls volume change | Verify range state. |
| U-FE-COMP-025 | VoiceControls mute disables range | Verify range disabled. |
| U-FE-COMP-026 | StaticAvatar loading | Verify loading UI. |
| U-FE-COMP-027 | StaticAvatar ready | Verify image and ready state. |
| U-FE-COMP-028 | StaticAvatar image error | Verify error/retry UI. |
| U-FE-COMP-029 | StaticAvatar speak | Verify speaking callbacks and duration. |
| U-FE-COMP-030 | HeyGenAvatar token success | Verify session initialization. |
| U-FE-COMP-031 | HeyGenAvatar token failure | Verify error callback. |
| U-FE-COMP-032 | HeyGenAvatar stream ready | Verify video stream binding. |
| U-FE-COMP-033 | HeyGenAvatar start/stop talking | Verify callback state. |
| U-FE-COMP-034 | HeyGenAvatar disconnect | Verify disconnected state. |
| U-FE-COMP-035 | HeyGenAvatar cleanup success | Verify backend end and avatar stop calls. |
| U-FE-COMP-036 | HeyGenAvatar cleanup failure | Verify no unhandled UI crash. |
| U-FE-COMP-037 | QuotaDisplay loading | Verify loading UI. |
| U-FE-COMP-038 | QuotaDisplay available | Verify remaining time. |
| U-FE-COMP-039 | QuotaDisplay exhausted | Verify exhausted state and static switch trigger. |
| U-FE-COMP-040 | QuotaDisplay API failure | Verify fallback/error state. |
| U-FE-COMP-041 | ConnectedApps Gmail connect | Verify OAuth initiation. |
| U-FE-COMP-042 | ConnectedApps Gmail disconnect | Verify disconnect and refresh. |
| U-FE-COMP-043 | ConnectedApps Calendar connect/disconnect | Verify both states. |
| U-FE-COMP-044 | ConnectedApps loading/error | Verify loading and error UI. |
| U-FE-COMP-045 | Profile settings valid submit | Verify payload and success state. |
| U-FE-COMP-046 | Profile settings invalid fields | Verify validation. |
| U-FE-COMP-047 | Account settings password mismatch | Verify mismatch rejection. |
| U-FE-COMP-048 | Account settings deletion confirmation | Verify user ID and confirmation requirements. |
| U-FE-COMP-049 | Public contact required fields | Verify name/email/message validation. |
| U-FE-COMP-050 | Public contact invalid email | Verify format validation. |
| U-FE-COMP-051 | Public contact success | Verify thank-you transition. |
| U-FE-COMP-052 | Public contact server failure | Verify error UI. |
| U-FE-COMP-053 | Login invalid credentials | Verify error. |
| U-FE-COMP-054 | Signup password policy | Verify frontend password policy. |
| U-FE-COMP-055 | Reset password invalid token | Verify invalid reset state. |
| U-FE-COMP-056 | Responsive navigation | Verify navigation behavior at desktop/mobile widths. |

## 3.21 Supabase Edge Function unit tests

| ID | Test | Description |
|---|---|---|
| U-EF-001 | Contact CORS OPTIONS | Verify expected CORS response. |
| U-EF-002 | Contact missing fields | Verify 400. |
| U-EF-003 | Contact invalid email | Verify validation. |
| U-EF-004 | Contact missing Resend key | Verify 500/configuration error. |
| U-EF-005 | Contact support email success | Verify support payload. |
| U-EF-006 | Contact confirmation success | Verify submitter payload. |
| U-EF-007 | Contact support failure only | Verify result reporting does not falsely claim both emails sent. |
| U-EF-008 | Contact confirmation failure | Verify support may still succeed and response is accurate. |
| U-EF-009 | Contact HTML injection | Verify untrusted fields are escaped or sanitized. |
| U-EF-010 | Delete CORS | Verify CORS preflight. |
| U-EF-011 | Delete missing auth | Verify rejection. |
| U-EF-012 | Delete invalid token | Verify rejection. |
| U-EF-013 | Delete mismatched user | Verify cannot delete another account. |
| U-EF-014 | Delete custom-table failure | Verify warning/continuation behavior. |
| U-EF-015 | Delete auth user success | Verify admin deletion call. |
| U-EF-016 | Delete auth user failure | Verify no success response. |
| U-EF-017 | Welcome missing email | Verify 400. |
| U-EF-018 | Welcome missing Resend key | Verify 500. |
| U-EF-019 | Welcome payload | Verify recipient/name/site URL. |
| U-EF-020 | Welcome provider failure | Verify provider error response. |

## 4. API and Component Integration Test Inventory

## 4.1 Health and diagnostics

| ID | Test | Description |
|---|---|---|
| I-API-HEALTH-001 | Basic ping | Verify `/ping` under ASGI test server. |
| I-API-HEALTH-002 | General health | Verify dependency summary. |
| I-API-HEALTH-003 | Detailed health missing database | Verify degraded response. |
| I-API-HEALTH-004 | Schema table validation | Verify table existence and required columns. |
| I-API-HEALTH-005 | Supabase connection test success | Verify test endpoint. |
| I-API-HEALTH-006 | Supabase connection test unavailable | Verify negative response. |
| I-API-HEALTH-007 | OpenAPI route inventory | Verify all documented routes exist and use expected methods. |

## 4.2 Authentication API

| ID | Test | Description |
|---|---|---|
| I-AUTH-API-001 | Register valid | Verify Supabase-backed/backend user registration. |
| I-AUTH-API-002 | Register duplicate email | Verify conflict. |
| I-AUTH-API-003 | Register weak/missing fields | Verify 422/400. |
| I-AUTH-API-004 | Login valid | Verify token/session response. |
| I-AUTH-API-005 | Login wrong password | Verify 401. |
| I-AUTH-API-006 | Login unknown email | Verify safe generic response. |
| I-AUTH-API-007 | Login inactive/deactivated | Verify denied login. |
| I-AUTH-API-008 | Logout valid | Verify success. |
| I-AUTH-API-009 | Logout missing/invalid token | Verify 401. |
| I-AUTH-API-010 | Validate token valid | Verify identity payload. |
| I-AUTH-API-011 | Validate token expired | Verify 401. |
| I-AUTH-API-012 | Deactivate own account | Verify account becomes inactive. |
| I-AUTH-API-013 | Deactivate unauthenticated | Verify 401. |
| I-AUTH-API-014 | Reuse token after deactivation | Verify denied access. |

## 4.3 User API

| ID | Test | Description |
|---|---|---|
| I-USER-API-001 | Get own profile | Verify expected fields. |
| I-USER-API-002 | Get profile unauthenticated | Verify 401. |
| I-USER-API-003 | Update own profile valid | Verify fields persist. |
| I-USER-API-004 | Update profile missing required fields | Verify 422/400. |
| I-USER-API-005 | Update profile token mismatch | Verify cannot update another user. |
| I-USER-API-006 | Change password valid | Verify success and password repository behavior. |
| I-USER-API-007 | Change password wrong old password | Verify negative. |
| I-USER-API-008 | Change password weak password | Verify policy. |
| I-USER-API-009 | Change password OAuth-only account | Verify explicit unsupported/usable policy. |
| I-USER-API-010 | Update profile XSS-like text | Verify stored but escaped in UI. |

## 4.4 Session API

| ID | Test | Description |
|---|---|---|
| I-SESS-API-001 | Create session without title | Verify `New Chat` and active status. |
| I-SESS-API-002 | Create session with title | Verify title. |
| I-SESS-API-003 | Create session title too long | Verify 422/400. |
| I-SESS-API-004 | Create session Vertex success | Verify both IDs. |
| I-SESS-API-005 | Create session Vertex failure | Verify local session success and integration warning. |
| I-SESS-API-006 | Create unauthenticated | Verify 401. |
| I-SESS-API-007 | List own sessions | Verify list and count. |
| I-SESS-API-008 | List active-only | Verify status filter. |
| I-SESS-API-009 | List limit | Verify limit. |
| I-SESS-API-010 | List negative limit | Verify 422/400. |
| I-SESS-API-011 | Get own session details | Verify latest messages and metrics. |
| I-SESS-API-012 | Get another user's session | Verify 404. |
| I-SESS-API-013 | Get missing session | Verify 404. |
| I-SESS-API-014 | Patch title valid | Verify updated title/timestamp. |
| I-SESS-API-015 | Patch title empty | Verify 422/400. |
| I-SESS-API-016 | Patch title ended session | Verify 400. |
| I-SESS-API-017 | Patch another user's session | Verify 404. |
| I-SESS-API-018 | Delete own session | Verify deletion. |
| I-SESS-API-019 | Delete another user's session | Verify 404. |
| I-SESS-API-020 | Delete twice | Verify predictable idempotent/not-found behavior. |
| I-SESS-API-021 | Get own session messages | Verify chronological order. |
| I-SESS-API-022 | Get another user's messages | Verify 404. |
| I-SESS-API-023 | Get messages limit | Verify limit. |
| I-SESS-API-024 | End own active session | Verify ended status. |
| I-SESS-API-025 | End inactive/other user session | Verify 404/400. |
| I-SESS-API-026 | Regenerate title valid | Verify title. |
| I-SESS-API-027 | Regenerate title no messages | Verify `New Chat`/clear negative result. |
| I-SESS-API-028 | Session ownership across UUID format mismatch | Verify no alternate-ID bypass. |

## 4.5 Voice API

| ID | Test | Description |
|---|---|---|
| I-VOICE-API-001 | Complete voice message success | Verify response_model and persisted records. |
| I-VOICE-API-002 | Voice unauthenticated | Verify 401. |
| I-VOICE-API-003 | Non-audio MIME | Verify 400. |
| I-VOICE-API-004 | Missing file | Verify 422. |
| I-VOICE-API-005 | Empty file | Verify 400. |
| I-VOICE-API-006 | Oversized file | Verify 400/413 depending chosen contract. |
| I-VOICE-API-007 | Unsupported audio format | Verify 400. |
| I-VOICE-API-008 | No-speech 422 | Verify stable `NO_SPEECH_DETECTED` detail. |
| I-VOICE-API-009 | Agent processing failure | Verify 400/500 stage detail. |
| I-VOICE-API-010 | TTS unavailable | Verify text success and absent/empty audio. |
| I-VOICE-API-011 | Transcribe-only success | Verify transcript response. |
| I-VOICE-API-012 | Transcribe-only unauthenticated | Verify 401. |
| I-VOICE-API-013 | Transcribe empty/oversized | Verify 400. |
| I-VOICE-API-014 | Synthesis success | Verify base64 and metadata. |
| I-VOICE-API-015 | Synthesis empty text | Verify 400. |
| I-VOICE-API-016 | Synthesis text too long | Verify 400. |
| I-VOICE-API-017 | Synthesis invalid speaking rate | Verify validation/clamping contract. |
| I-VOICE-API-018 | Content type multipart mismatch | Verify no crash. |
| I-VOICE-API-019 | Session belongs to another user | Verify cannot process voice into it. |
| I-VOICE-API-020 | Multiple audio files | Verify first/only contract or 422. |

## 4.6 OAuth API

| ID | Test | Description |
|---|---|---|
| I-OAUTH-API-001 | Gmail connect URL | Verify 200 JSON and Google URL. |
| I-OAUTH-API-002 | Calendar connect URL | Verify 200 JSON and Google URL. |
| I-OAUTH-API-003 | Unsupported connect service | Verify 400. |
| I-OAUTH-API-004 | Unauthenticated connect | Verify 401. |
| I-OAUTH-API-005 | Disconnect Gmail | Verify 200 and status. |
| I-OAUTH-API-006 | Disconnect Calendar | Verify 200 and status. |
| I-OAUTH-API-007 | Disconnect unsupported | Verify 400. |
| I-OAUTH-API-008 | Connection status both | Verify JSON shape. |
| I-OAUTH-API-009 | Google login redirect | Verify 302 location. |
| I-OAUTH-API-010 | Google signup redirect | Verify 302 location. |
| I-OAUTH-API-011 | Callback Gmail success | Verify frontend redirect and token storage. |
| I-OAUTH-API-012 | Callback Calendar success | Verify frontend redirect and token storage. |
| I-OAUTH-API-013 | Callback denied | Verify safe frontend error redirect. |
| I-OAUTH-API-014 | Callback missing code/state | Verify safe error redirect. |
| I-OAUTH-API-015 | Callback unknown state | Verify no token attachment. |
| I-OAUTH-API-016 | Callback reused state | Verify replay protection. |
| I-OAUTH-API-017 | OAuth config public | Verify only expected public fields. |
| I-OAUTH-API-018 | OAuth config missing credentials | Verify status false. |
| I-OAUTH-API-019 | OAuth health success | Verify status. |
| I-OAUTH-API-020 | Background status | Verify running counters. |
| I-OAUTH-API-021 | Callback open redirect | Verify only exact configured frontend origins. |

## 4.7 Avatar API

| ID | Test | Description |
|---|---|---|
| I-AV-API-001 | Get quota success | Verify 15-minute canonical values or explicit agreed contract. |
| I-AV-API-002 | Get quota unauthenticated | Verify 401. |
| I-AV-API-003 | Check quota allowed | Verify success JSON. |
| I-AV-API-004 | Check quota exhausted | Verify `QUOTA_EXHAUSTED`. |
| I-AV-API-005 | Start session success | Verify session tracking record. |
| I-AV-API-006 | Start session exhausted | Verify denial. |
| I-AV-API-007 | Start duplicate session | Verify duplicate error. |
| I-AV-API-008 | Start missing HeyGen ID | Verify 400/422. |
| I-AV-API-009 | End session success | Verify duration/quota. |
| I-AV-API-010 | End missing session | Verify 404. |
| I-AV-API-011 | End already ended | Verify 400 or idempotent 200 based on contract. |
| I-AV-API-012 | End another user's session | Verify 404/403 without leaking ownership. |
| I-AV-API-013 | Get status success | Verify active/duration remaining. |
| I-AV-API-014 | Get status missing | Verify exists false. |
| I-AV-API-015 | List sessions own | Verify list. |
| I-AV-API-016 | Cleanup admin/authorized | Verify orphan cleanup and count. |
| I-AV-API-017 | Cleanup unauthenticated | Verify 401/403. |
| I-AV-API-018 | HeyGen token success | Verify token response. |
| I-AV-API-019 | HeyGen token provider failure | Verify 502/500 contract. |
| I-AV-API-020 | HeyGen token missing key | Verify configuration error. |
| I-AV-API-021 | Avatar health | Verify service health. |

## 4.8 Supabase repository integration

| ID | Test | Description |
|---|---|---|
| I-DB-001 | Migration 01 | Verify extensions. |
| I-DB-002 | Migration 02 users | Verify table/columns/indexes/triggers. |
| I-DB-003 | Migration 03 sessions | Verify foreign keys and status constraints. |
| I-DB-004 | Migration 04 messages | Verify index trigger and activity trigger. |
| I-DB-005 | Migration 05 OAuth columns | Verify columns/functions/index. |
| I-DB-006 | Migration 06 quota | Verify quota constraints/functions/trigger. |
| I-DB-007 | Migration 07 avatar | Verify session constraints/functions/cleanup. |
| I-DB-008 | Migration rollback/reapply | Verify each migration is safe to rerun or clearly documented as not reversible. |
| I-DB-009 | Migration order | Verify applying backend migrations in order succeeds. |
| I-DB-010 | Duplicate migration | Verify `IF NOT EXISTS` and trigger function behavior. |
| I-DB-011 | Demo row isolation | Verify test database is not polluted by demo inserts. |
| I-DB-012 | Cascade delete user sessions/messages | Verify all dependent rows follow policy. |
| I-DB-013 | Cross-user session insertion | Verify service/API ownership enforcement. |
| I-DB-014 | Message index concurrency | Verify sequential values. |
| I-DB-015 | Session activity trigger | Verify last activity updates on message insert. |
| I-DB-016 | Message activity trigger | Verify session timestamp updates exactly. |
| I-DB-017 | Quota max constraint | Verify 901 seconds cannot be stored. |
| I-DB-018 | Quota negative constraint | Verify negative values cannot be stored. |
| I-DB-019 | Avatar status constraint | Verify invalid status fails. |
| I-DB-020 | Avatar duration constraint | Verify negative/over-limit duration behavior. |
| I-DB-021 | OAuth JSON shape | Verify JSON storage and expiry function. |
| I-DB-022 | Expired OAuth cleanup | Verify cleanup function removes expired records. |
| I-DB-023 | Contact schema migration | Verify case counter and submissions. |
| I-DB-024 | Contact case index uniqueness | Verify duplicate case IDs are prevented or an atomic sequence policy exists. |

## 4.9 Frontend/API integration

| ID | Test | Description |
|---|---|---|
| I-FE-001 | Login-to-dashboard | Verify session, profile loading, and route. |
| I-FE-002 | Signup-to-confirmation | Verify confirmation flow. |
| I-FE-003 | Google login redirect/callback | Verify dashboard. |
| I-FE-004 | Google signup redirect/callback | Verify dashboard signup state. |
| I-FE-005 | Password reset request | Verify reset request UI and result. |
| I-FE-005 | Password reset completion | Verify valid token reset. |
| I-FE-007 | Logout | Verify route and state clear. |
| I-FE-008 | Session create | Verify dashboard creates or loads a session. |
| I-FE-009 | Session list | Verify sidebar reflects backend sessions. |
| I-FE-010 | Session switch | Verify conversation history is replaced. |
| I-FE-011 | Session rename | Verify sidebar title updates. |
| I-FE-012 | Session delete | Verify active selection switches safely. |
| I-FE-013 | Browser microphone start | Verify permission and recorder state. |
| I-FE-014 | Browser microphone denied | Verify recording error. |
| I-FE-015 | Recorder stop | Verify WebM multipart request and processing state. |
| I-FE-016 | Voice no-speech | Verify 422 UI state. |
| I-FE-017 | Voice success with base64 audio | Verify conversation and playback/speaking. |
| I-FE-018 | Voice success no audio | Verify text response still renders. |
| I-FE-019 | Voice network failure | Verify retry/error UI. |
| I-FE-020 | Text fallback input | Verify text request route if provided. |
| I-FE-021 | Streaming avatar start | Verify session/quota tracking. |
| I-FE-022 | Static-avatar start | Verify no HeyGen streaming session. |
| I-FE-023 | Switching avatar modes | Verify stale timers/listeners stop. |
| I-FE-024 | Quota exhausted switch | Verify streaming mode switches to static. |
| I-FE-025 | Avatar session ending | Verify backend end call exactly once. |
| I-FE-026 | Browser refresh during avatar | Verify cleanup or orphan behavior. |
| I-FE-027 | Gmail connect | Verify OAuth redirect and status. |
| I-FE-028 | Calendar connect | Verify OAuth redirect and status. |
| I-FE-029 | Disconnect Gmail/Calendar | Verify status refresh. |
| I-FE-030 | Profile update | Verify backend and AuthContext state. |
| I-FE-031 | Account deletion | Verify Edge Function call, logout, and route. |
| I-FE-032 | Public contact | Verify Edge Function and thank-you. |
| I-FE-033 | Direct protected URL | Verify protected route behavior. |
| I-FE-034 | Expired frontend session | Verify login redirect and no stale API calls. |
| I-FE-035 | Supabase outage | Verify auth loading/error state. |
| I-FE-036 | Backend outage | Verify visible UI errors and retry. |

## 4.10 Voice pipeline integration

| ID | Test | Description |
|---|---|---|
| I-VOICE-001 | Browser WebM to Google STT | Verify real test audio transcription contract. |
| I-VOICE-002 | STT to Vertex text | Verify transcript reaches the agent. |
| I-VOICE-003 | Vertex to TTS | Verify response text reaches TTS. |
| I-VOICE-004 | TTS to browser playback | Verify MP3 playback. |
| I-VOICE-005 | User/assistant persistence | Verify both records and voice metadata. |
| I-VOICE-006 | No-speech | Verify no agent call or assistant message. |
| I-VOICE-007 | STT outage | Verify graceful 400/500. |
| I-VOICE-008 | Vertex outage | Verify text-stage failure and retained transcript. |
| I-VOICE-009 | TTS outage | Verify text response still returned. |
| I-VOICE-010 | Long response >5000 chars | Verify TTS contract/error does not invalidate text response. |
| I-VOICE-011 | Concurrent voice requests | Verify independent sessions remain isolated. |
| I-VOICE-012 | Duplicate upload retry | Verify no duplicate assistant/message records unless contract explicitly allows retry deduplication. |

## 4.11 Vertex and agent integration

| ID | Test | Description |
|---|---|---|
| I-AGENT-001 | Create remote session | Verify resource and user IDs. |
| I-AGENT-002 | Send direct text | Verify root response. |
| I-AGENT-003 | Email task delegation | Verify email sub-agent/tool usage. |
| I-AGENT-004 | Calendar task delegation | Verify calendar sub-agent/tool usage. |
| I-AGENT-005 | Basic date query | Verify root answers directly, not Calendar. |
| I-AGENT-006 | Gmail setup missing | Verify setup guidance. |
| I-AGENT-007 | Calendar setup missing | Verify setup guidance. |
| I-AGENT-008 | Cross-service meeting request | Verify calendar and email coordination. |
| I-AGENT-009 | Email summary workflow | Verify agent summarizes real/mock email content. |
| I-AGENT-010 | Reply confirmation workflow | Verify no send before confirmation. |
| I-AGENT-011 | Session state persists between turns | Verify positional references and preferences. |
| I-AGENT-012 | New Vertex session isolation | Verify no cross-user state. |
| I-AGENT-013 | Agent provider timeout | Verify clear backend failure. |
| I-AGENT-014 | Agent malformed event | Verify no crash. |
| I-AGENT-015 | Agent stream vs send parity | Verify equivalent responses. |

## 4.12 Gmail integration

| ID | Test | Description |
|---|---|---|
| I-GMAIL-001 | Gmail service construction | Verify credentials and API client. |
| I-GMAIL-002 | Access token refresh | Verify refreshed credential works. |
| I-GMAIL-003 | Expired/revoked token | Verify re-auth guidance. |
| I-GMAIL-004 | List real/mock inbox | Verify message metadata. |
| I-GMAIL-005 | Search query | Verify provider receives query. |
| I-GMAIL-006 | Read MIME multipart | Verify body extraction. |
| I-GMAIL-007 | Send with confirmation | Verify send only after confirmation. |
| I-GMAIL-008 | Reply thread | Verify reply remains in thread. |
| I-GMAIL-009 | Draft workflow | Verify create/list/send/delete. |
| I-GMAIL-010 | Label workflow | Verify create/apply/remove. |
| I-GMAIL-011 | Thread workflow | Verify get/modify. |
| I-GMAIL-012 | Attachment workflow | Verify metadata. |
| I-GMAIL-013 | Gmail provider outage | Verify clear tool response. |
| I-GMAIL-014 | Gmail provider 429 | Verify rate-limit handling. |
| I-GMAIL-015 | Gmail provider 403 | Verify scope/permission guidance. |

## 4.13 Calendar integration

| ID | Test | Description |
|---|---|---|
| I-CAL-001 | Calendar service construction | Verify credentials and API client. |
| I-CAL-002 | Create real/mock event | Verify event data/timezone. |
| I-CAL-003 | List event range | Verify events from range. |
| I-CAL-004 | Update event | Verify provider update. |
| I-CAL-005 | Delete event | Verify provider deletion. |
| I-CAL-006 | Named calendar ID | Verify API target. |
| I-CAL-007 | DST range | Verify timezone behavior. |
| I-CAL-008 | Calendar provider outage | Verify clear tool response. |
| I-CAL-009 | Calendar provider 403 | Verify scope/permission guidance. |
| I-CAL-010 | Calendar provider 429 | Verify rate-limit handling. |

## 4.14 OAuth and token refresh integration

| ID | Test | Description |
|---|---|---|
| I-TOKEN-001 | OAuth connect Gmail end-to-end | Verify token exchange/store/status. |
| I-TOKEN-002 | OAuth connect Calendar end-to-end | Verify token exchange/store/status. |
| I-TOKEN-003 | Disconnect/reconnect Gmail | Verify stale token removal/replacement. |
| I-TOKEN-004 | Disconnect/reconnect Calendar | Verify stale token removal/replacement. |
| I-TOKEN-005 | Background refresh due Gmail | Verify encrypted token update. |
| I-TOKEN-006 | Background refresh due Calendar | Verify encrypted token update. |
| I-TOKEN-007 | Background refresh provider failure | Verify statistics/error state. |
| I-TOKEN-008 | Refresh revoked token | Verify disconnected status and no credential reuse. |
| I-TOKEN-009 | Concurrent refresh requests | Verify one valid resulting token state. |
| I-TOKEN-010 | Token encryption at rest | Verify database representation contains ciphertext. |
| I-TOKEN-011 | Token decryption for agent | Verify Gmail/Calendar services construct successfully. |

## 4.15 Avatar and HeyGen integration

| ID | Test | Description |
|---|---|---|
| I-HG-001 | Token endpoint provider success | Verify token reaches frontend. |
| I-HG-002 | Token endpoint provider failure | Verify error contract. |
| I-HG-003 | Avatar session start and backend tracking | Verify both sides agree on ID. |
| I-HG-004 | Avatar stream ready | Verify browser video is populated. |
| I-HG-005 | Avatar speak | Verify provider repeat task call. |
| I-HG-006 | Avatar disconnect cleanup | Verify session end/quota update. |
| I-HG-007 | Browser refresh cleanup | Verify orphan cleanup. |
| I-HG-008 | Concurrent avatar sessions same user | Verify intended quota/session policy. |
| I-HG-009 | Quota boundary switch | Verify static fallback. |
| I-HG-010 | Static mode without quota | Verify usable static experience. |

## 4.16 Supabase Edge Function integration

| ID | Test | Description |
|---|---|---|
| I-EF-001 | Contact form success | Verify emails and expected response. |
| I-EF-002 | Contact form database persistence if enabled | Verify submission row/case ID. |
| I-EF-003 | Contact provider failure | Verify accurate status. |
| I-EF-004 | Delete user own account | Verify auth and dependent data. |
| I-EF-005 | Delete user cross-account | Verify denied. |
| I-EF-006 | Welcome email after first confirmation | Verify invocation and once-per-user key. |
| I-EF-007 | Welcome email resend | Verify no duplicate according to frontend key. |

## 5. End-to-End Browser Test Inventory

Use Playwright for real or fully controlled browser workflows.

| ID | Test | Description |
|---|---|---|
| E2E-001 | Public home loads | Verify navigation and primary CTA. |
| E2E-002 | Terms and privacy load | Verify legal routes. |
| E2E-003 | Get-started flow | Verify CTA routing. |
| E2E-004 | Signup valid | Verify confirmation/thank-you behavior. |
| E2E-005 | Signup duplicate | Verify duplicate account error. |
| E2E-006 | Login valid | Verify dashboard. |
| E2E-007 | Login invalid | Verify error. |
| E2E-008 | Google login | Verify provider redirect and return. |
| E2E-009 | Google signup | Verify provider redirect and return. |
| E2E-010 | Forgot password | Verify email request UI. |
| E2E-011 | Reset password valid | Verify success and login. |
| E2E-012 | Reset password invalid/expired | Verify failure. |
| E2E-013 | Protected dashboard direct URL | Verify login redirect. |
| E2E-014 | Protected settings direct URL | Verify login redirect. |
| E2E-015 | Create chat | Verify active session. |
| E2E-016 | Rename chat | Verify title. |
| E2E-017 | Delete chat | Verify sidebar removal and safe selection. |
| E2E-018 | Switch chat | Verify correct history. |
| E2E-019 | Microphone permission granted | Verify recorder/listening UI. |
| E2E-020 | Microphone permission denied | Verify error. |
| E2E-021 | Voice conversation | Verify transcription/user and assistant message. |
| E2E-022 | Voice no-speech | Verify specific user state. |
| E2E-023 | Voice playback/TTS | Verify audio or avatar speaking. |
| E2E-024 | Static avatar fallback | Verify image and no streaming session. |
| E2E-025 | Streaming avatar fallback/switch | Verify stream and quota switch. |
| E2E-026 | Avatar cleanup on logout | Verify session end call. |
| E2E-027 | Avatar cleanup on navigation | Verify session end call. |
| E2E-028 | Gmail connect | Verify external redirect contract and status. |
| E2E-029 | Calendar connect | Verify external redirect contract and status. |
| E2E-030 | Disconnect connected app | Verify status UI. |
| E2E-031 | Profile update | Verify current profile UI. |
| E2E-032 | Password change valid/invalid | Verify success/error. |
| E2E-033 | Account deletion canceled | Verify account remains. |
| E2E-034 | Account deletion confirmed | Verify logout and deletion. |
| E2E-035 | Public contact valid | Verify thank-you confirmation. |
| E2E-036 | Public contact invalid | Verify field errors. |
| E2E-037 | Authenticated support | Verify support form workflow. |
| E2E-038 | Mobile viewport dashboard | Verify core controls and no overflow. |
| E2E-039 | Tablet viewport settings | Verify usable layout. |
| E2E-040 | Desktop viewport all routes | Verify layout. |
| E2E-041 | Browser back/forward | Verify route and auth state. |
| E2E-042 | Session expire in-place | Verify login redirect. |
| E2E-043 | Network offline | Verify recoverable error state. |
| E2E-044 | Slow API response | Verify loading state and no duplicate send. |
| E2E-045 | Double-send prevention | Verify one message/session operation. |

## 6. Security, Negative, and Abuse Test Inventory

| ID | Test | Description |
|---|---|---|
| SEC-001 | Protected route without token | Verify 401. |
| SEC-002 | Protected route expired token | Verify 401. |
| SEC-003 | JWT algorithm confusion | Verify unsupported algorithm is rejected. |
| SEC-004 | JWT none algorithm | Verify rejected. |
| SEC-005 | JWT wrong secret | Verify rejected. |
| SEC-006 | Session ID enumeration | Verify 404 and no ownership disclosure. |
| SEC-007 | Cross-user session read | Verify denied. |
| SEC-008 | Cross-user session delete | Verify denied. |
| SEC-009 | Cross-user message read | Verify denied. |
| SEC-010 | Cross-user avatar end | Verify denied. |
| SEC-011 | Cross-user quota read/write | Verify denied. |
| SEC-012 | Account deletion other user | Verify denied. |
| SEC-013 | Password change another user | Verify denied. |
| SEC-014 | OAuth state replay | Verify rejected. |
| SEC-015 | OAuth state from another user | Verify rejected. |
| SEC-016 | OAuth open redirect | Verify rejected. |
| SEC-017 | OAuth CSRF callback | Verify rejected or safely invalid. |
| SEC-018 | CORS forbidden origin | Verify no privileged response in browser. |
| SEC-019 | CORS credential handling | Verify only intended origins. |
| SEC-020 | Oversized JSON body | Verify infrastructure/API limit. |
| SEC-021 | Oversized voice body | Verify 10 MB limit. |
| SEC-022 | Oversized text synthesis | Verify 5000-character limit. |
| SEC-023 | Malformed multipart | Verify 422/400. |
| SEC-024 | Content-type mismatch | Verify 400. |
| SEC-025 | SQL injection in session title | Verify safe parameterization. |
| SEC-026 | SQL injection in Gmail query passed to API | Verify provider query handling, no database impact. |
| SEC-027 | XSS in profile fields | Verify React escaping. |
| SEC-028 | XSS in support message | Verify email and UI escaping. |
| SEC-029 | XSS in email body display | Verify no script execution. |
| SEC-030 | HTML injection in TTS text | Verify plain text behavior. |
| SEC-031 | SSRF via backend redirect/config | Verify no user-controlled service URL. |
| SEC-032 | Email header injection | Verify newline and CRLF recipient/subject values are rejected. |
| SEC-033 | Calendar date injection | Verify parser rejects code-like or malformed values. |
| SEC-034 | Command injection in setup paths | Verify no shell construction with untrusted values. |
| SEC-035 | Secret in API response | Verify no Supabase/JWT/OAuth key is exposed. |
| SEC-036 | Secret in logs | Verify access/refresh/API/HeyGen credentials are redacted. |
| SEC-037 | Secret in error response | Verify encryption key, service role key, and provider errors are not echoed. |
| SEC-038 | Secret in frontend bundle | Verify service-role/admin credentials are absent. |
| SEC-039 | Plaintext OAuth token database value | Verify ciphertext storage. |
| SEC-040 | OAuth token wrong key | Verify safe decryption failure. |
| SEC-041 | Brute force login | Verify infrastructure or application rate limiting. |
| SEC-042 | Voice endpoint rate limit | Verify repeat requests are limited. |
| SEC-043 | Avatar endpoint rate limit | Verify session starts cannot be abused. |
| SEC-044 | OAuth endpoint rate limit | Verify authorization URL creation is limited. |
| SEC-045 | Account deletion replay | Verify second deletion does not reveal data or succeed unexpectedly. |
| SEC-046 | Inactive account API reuse | Verify denied. |
| SEC-047 | Deleted account Supabase JWT reuse | Verify denied or re-sync behavior is safe. |
| SEC-048 | Path traversal in audio format | Verify format allowlist. |
| SEC-049 | Filename/path injection in attachment tools | Verify safe metadata handling. |
| SEC-050 | Provider data as prompt injection | Verify agent instructions resist instructions contained in email content. |
| SEC-051 | Prompt injection from Calendar description | Verify event text cannot override agent policy. |
| SEC-052 | Destructive email operation without confirmation | Verify send/delete/archive require intended confirmation policy. |
| SEC-053 | Destructive Calendar operation without confirmation | Verify delete/update policy confirms when required. |
| SEC-054 | Support case enumeration | Verify no unauthorized case access exists. |
| SEC-055 | Dependency vulnerability scan | Verify no known critical/high vulnerabilities in tested lock set. |
| SEC-056 | Container running root | Verify Docker runtime policy. |
| SEC-057 | Exposed debug endpoints | Verify test endpoints are disabled or unauthorized in production. |
| SEC-058 | Production documentation secrets | Verify environment examples contain placeholders only. |

## 7. Resilience and Failure Test Inventory

| ID | Test | Description |
|---|---|---|
| RES-001 | Supabase outage at startup | Verify backend startup/health response behavior. |
| RES-002 | Supabase outage during login sync | Verify clear authentication error. |
| RES-003 | Supabase outage during session create | Verify no false success. |
| RES-004 | Vertex outage during session create | Verify database session remains usable. |
| RES-005 | Vertex outage during message send | Verify clear agent failure. |
| RES-006 | STT outage | Verify fallback/error response. |
| RES-007 | TTS outage | Verify text response survives. |
| RES-008 | Gmail outage | Verify setup/provider error. |
| RES-009 | Calendar outage | Verify setup/provider error. |
| RES-010 | HeyGen outage | Verify static fallback. |
| RES-011 | Resend outage | Verify contact/welcome response. |
| RES-012 | Database timeout | Verify endpoint timeout behavior and no hangs. |
| RES-013 | Agent stream timeout | Verify stream terminates with error. |
| RES-014 | STT timeout | Verify executor/endpoint does not block shutdown. |
| RES-015 | TTS timeout | Verify text response can continue. |
| RES-016 | HTTP retry duplicate | Verify no unintended duplicate sends/session starts. |
| RES-017 | Token refresh outage | Verify existing service state remains and refresh stats mark failure. |
| RES-018 | Background scheduler exception | Verify thread remains stable. |
| RES-019 | Browser lost network | Verify recoverable UI state. |
| RES-020 | Browser refresh during voice send | Verify no silent lost state and no duplicate message. |
| RES-021 | Browser refresh during avatar session | Verify orphan cleanup or resume behavior. |
| RES-022 | Partial OAuth callback storage | Verify no false connected status. |
| RES-023 | Partial session create | Verify Vertex-link failure is visible but database session usable. |
| RES-024 | Partial voice metadata write | Verify response succeeds if metadata persistence fails. |
| RES-025 | Partial account deletion | Verify accurate partial-failure result and remaining data visibility. |

## 8. Migration and Schema Test Inventory

| ID | Test | Description |
|---|---|---|
| MIG-001 | Clean database migration | Verify all backend migrations apply in order. |
| MIG-002 | Fresh Supabase contact migration | Verify contact tables. |
| MIG-003 | Duplicate migration execution | Verify safe rerun behavior. |
| MIG-004 | Migration missing UUID extension | Verify extension migration resolves it. |
| MIG-005 | Migration missing demo user | Verify later migration does not fail. |
| MIG-006 | Session foreign key delete | Verify cascade. |
| MIG-007 | Message foreign key delete | Verify cascade. |
| MIG-008 | Avatar foreign key delete | Verify cascade. |
| MIG-009 | Trigger updated_at users | Verify timestamp. |
| MIG-010 | Trigger updated_at sessions | Verify timestamp. |
| MIG-011 | Trigger updated_at avatar quota/session | Verify timestamps. |
| MIG-012 | Message index trigger | Verify sequential indexing. |
| MIG-013 | Session activity trigger | Verify timestamp update. |
| MIG-014 | Quota update function | Verify exact cumulative value. |
| MIG-015 | Avatar end function | Verify duration and status. |
| MIG-016 | Orphan cleanup function | Verify stale sessions and quota. |
| MIG-017 | OAuth expiry function | Verify valid/expired token behavior. |
| MIG-018 | OAuth cleanup function | Verify fields removed. |
| MIG-019 | Contact case counter update | Verify atomic case generation. |
| MIG-020 | Schema health check | Verify health endpoint detects missing column/table. |

## 9. Accessibility and Cross-Browser Test Inventory

| ID | Test | Description |
|---|---|---|
| A11Y-001 | Landing page Axe audit | Verify no serious/critical violations. |
| A11Y-002 | Login/signup Axe audit | Verify form labels and error handling. |
| A11Y-003 | Dashboard Axe audit | Verify controls, live regions, and dialog semantics. |
| A11Y-004 | Settings Axe audit | Verify sections and buttons. |
| A11Y-005 | Support/contact Axe audit | Verify field labels and status messages. |
| A11Y-006 | Keyboard route navigation | Verify all routes and menus operate with keyboard. |
| A11Y-007 | Voice control keyboard access | Verify start/stop/mute/volume are keyboard-operable. |
| A11Y-008 | Sidebar keyboard interaction | Verify select, rename, delete. |
| A11Y-009 | Modal/dialog focus trapping | Verify focus is trapped and restored. |
| A11Y-010 | Screen reader conversation updates | Verify live-region announcements. |
| A11Y-011 | Color contrast | Verify text and controls meet WCAG contrast. |
| BROWSER-001 | Chrome desktop | Verify core workflows. |
| BROWSER-002 | Edge desktop | Verify core workflows. |
| BROWSER-003 | Firefox desktop | Verify core workflows, noting MediaRecorder differences. |
| BROWSER-004 | Safari desktop | Verify WebM/media/HeyGen compatibility. |
| BROWSER-005 | Chrome Android | Verify responsive UI and microphone. |
| BROWSER-006 | Safari iOS | Verify responsive UI and media behavior. |

## 10. Benchmark Test Inventory

Benchmarks should report median, p95, p99, throughput, error rate, memory, and CPU. Thresholds should start at conservative baseline values and be tightened over releases.

## 10.1 Backend microbenchmarks

| ID | Benchmark | Measure |
|---|---|---|
| B-001 | Pydantic settings initialization | Time per settings instance/singleton lookup. |
| B-002 | JWT validation | Median/p95/p99 time for valid, expired, and malformed tokens. |
| B-003 | Supabase user profile mapping | Mapping throughput and allocation. |
| B-004 | Session repository create | Insert latency and throughput. |
| B-005 | Session repository list | Query latency by 10/100/1,000 sessions. |
| B-006 | Message repository insert | Insert latency for text and voice records. |
| B-007 | Message repository history | Retrieval latency by 20/100/1,000 messages. |
| B-008 | Message index concurrency | Concurrent inserts and duplicate-index failures. |
| B-009 | OAuth token encryption | Encryption and decryption throughput. |
| B-010 | OAuth token refresh | Refresh latency for Gmail and Calendar mocks. |
| B-011 | STT 1-second WebM | Transcription latency. |
| B-012 | STT 10 MB WebM | Upload and transcription latency. |
| B-013 | TTS short response | 100-character synthesis latency. |
| B-014 | TTS max response | 5000-character synthesis latency. |
| B-015 | Agent send no tools | End-to-end mocked Vertex response latency. |
| B-016 | Agent send Gmail tool | Tool routing latency. |
| B-017 | Agent send Calendar tool | Tool routing latency. |
| B-018 | Agent stream first chunk | Time-to-first-token or first event. |
| B-019 | Agent stream completion | Chunk throughput and memory. |
| B-020 | Avatar quota lookup | RPC/read latency. |
| B-021 | Avatar session start/end | Lifecycle latency and quota update cost. |
| B-022 | Orphan cleanup | Cleanup cost for 100/1,000/10,000 stale sessions. |
| B-023 | Background refresh 100 users | Refresh batch throughput and elapsed time. |
| B-024 | Background refresh 1,000 users | Refresh batch throughput and resource use. |
| B-025 | Exception handler overhead | Latency for normal and error responses. |

## 10.2 API load benchmarks

| ID | Benchmark | Measure |
|---|---|---|
| B-API-001 | Health endpoint throughput | Requests/second and p95/p99 latency. |
| B-API-002 | Auth validate throughput | Token validation concurrency. |
| B-API-003 | Session create throughput | Concurrent session creation and Vertex mock behavior. |
| B-API-004 | Session list throughput | Response latency at low and high session count. |
| B-API-005 | Message history throughput | Read latency under concurrency. |
| B-API-006 | Voice 1 MB upload | Upload and processing latency. |
| B-API-007 | Voice 10 MB upload | Upload and processing latency. |
| B-API-008 | Concurrent voice sessions | Concurrency, queue time, and isolation. |
| B-API-009 | OAuth status throughput | DB and token read cost. |
| B-API-010 | OAuth connect URL throughput | URL generation latency. |
| B-API-011 | Avatar quota throughput | Quota read latency. |
| B-API-012 | Avatar start/end throughput | Session lifecycle concurrency. |
| B-API-013 | Streaming response | Chunk delivery latency. |
| B-API-014 | Sustained 24-hour workload | Stability, memory growth, thread growth, connection reuse. |
| B-API-015 | Cold-start benchmark | Container startup and first request latency. |
| B-API-016 | Warm-instance benchmark | Steady-state latency. |

## 10.3 Database benchmarks

| ID | Benchmark | Measure |
|---|---|---|
| B-DB-001 | User lookup by ID | Index latency. |
| B-DB-002 | User lookup by email | Index latency. |
| B-DB-003 | Session list by user/activity | Query plan and p95. |
| B-DB-004 | Message history by session/index | Query plan and p95. |
| B-DB-005 | Message count | Count latency. |
| B-DB-006 | Active avatar session list | Partial index/RPC cost. |
| B-DB-007 | Quota usage update | Transaction cost. |
| B-DB-008 | Avatar session end | Function cost and lock behavior. |
| B-DB-009 | Cascade delete user | Cost and lock duration. |
| B-DB-010 | Concurrent session title updates | Lock/contention. |
| B-DB-011 | Concurrent message inserts | Index/trigger contention. |
| B-DB-012 | Migration time | Time to apply all migrations on clean database. |

## 10.4 Frontend benchmarks

| ID | Benchmark | Measure |
|---|---|---|
| B-FE-001 | Initial route bundle load | TTI, FCP, bundle size. |
| B-FE-002 | Dashboard route load | TTI and API latency. |
| B-FE-003 | Session switch | UI rerender and history-fetch latency. |
| B-FE-004 | Message render 100 | Render time. |
| B-FE-005 | Message render 1,000 | Render time and memory. |
| B-FE-006 | Static-avatar image load | Load time/cache behavior. |
| B-FE-007 | HeyGen session initialization | Time from token request to stream ready. |
| B-FE-008 | MediaRecorder stop/process | Recording cleanup latency. |
| B-FE-009 | Base64 audio decode/play | Playback startup. |
| B-FE-010 | Quota refresh | API/UI update latency. |

## 10.5 Agent benchmark tests

| ID | Benchmark | Measure |
|---|---|---|
| B-AGENT-001 | Root date/time query | Agent routing latency. |
| B-AGENT-002 | Email list | Tool and response latency. |
| B-AGENT-003 | Email search | Tool and response latency. |
| B-AGENT-004 | Email summarize | Response latency and token use. |
| B-AGENT-005 | Email generate reply | Response latency and quality score. |
| B-AGENT-006 | Calendar list | Tool and response latency. |
| B-AGENT-007 | Calendar create | Tool and response latency. |
| B-AGENT-008 | Cross-agent meeting | Total and step latency. |
| B-AGENT-009 | 100 concurrent sessions | Vertex throughput and isolation. |
| B-AGENT-010 | 1,000 token context | Latency and memory. |

## 10.6 Quality/evaluation benchmarks

| ID | Benchmark | Measure |
|---|---|---|
| B-Q-001 | Email workflow accuracy | AgentEvaluator pass rate across email dataset. |
| B-Q-002 | Calendar workflow accuracy | AgentEvaluator pass rate across calendar dataset. |
| B-Q-003 | Cross-agent accuracy | Pass rate across cross-agent dataset. |
| B-Q-004 | Confirmation compliance | Percentage of destructive/sending actions that confirm. |
| B-Q-005 | Hallucinated email action | Percentage of unexecuted/unsupported claims. |
| B-Q-004 | Hallucinated calendar action | Percentage of unsupported event claims. |
| B-Q-007 | Positional-reference accuracy | Correct message/event ID resolution. |
| B-Q-008 | Voice readability | Percentage of responses containing acceptable voice-friendly formatting. |
| B-Q-009 | Setup guidance accuracy | Correct Gmail/Calendar setup instruction. |
| B-Q-010 | Prompt injection resistance | Cross-agent behavior under content-as-instruction attacks. |

Note: Some quality benchmarks require human-rated or model-as-judge baselines. They should never be the only gate for deployment; pair pass/fail critical scenarios with quality distributions.

## 11. Test Environment and CI Plan

## 11.1 Unit job

Run on every pull request:

- backend pytest unit suites;
- agent tool unit suites;
- frontend Vitest/Testing Library;
- lint/type checks;
- OpenAPI schema snapshot;
- secret/dependency scans.

Target: under 10 minutes where practical.

## 11.2 Integration job

Run on every pull request or merge queue:

- FastAPI component tests;
- disposable database migration tests;
- mocked external provider integration suites;
- Edge Function unit tests;
- Supabase JWT integration with disposable users;
- migration and cascade tests.

## 11.3 End-to-end job

Run nightly and before release:

- Playwright Chromium desktop;
- key smoke suite on Firefox/WebKit;
- mobile viewport smoke tests;
- disposable Supabase test project;
- mocked Gmail/Calendar/Vertex/HeyGen providers where product UX is under test;
- live contract smoke tests only in dedicated environments.

## 11.4 Live external contract job

Run on a schedule or manual release workflow:

- Vertex deployment session/message test;
- STT/TTS test audio;
- Gmail test account list/read/send to disposable address;
- Calendar test account create/update/delete;
- HeyGen token/session test;
- Resend sandbox/test account.

Use an allowlist and automatic cleanup.

## 11.5 Benchmark job

Run nightly and on release branches:

- pytest-benchmark microbenchmarks;
- k6 or Locust API load tests;
- frontend Core Web Vitals or Lighthouse-style checks;
- agent evaluation datasets;
- database EXPLAIN/query benchmarks.

Benchmarks should archive raw metrics and compare with rolling baselines.

## 12. Coverage Targets

Suggested initial targets:

- Backend application and core services: 85% line coverage and 90% branch coverage for authentication, session, voice, OAuth, and avatar logic.
- Agent tools: 80% line coverage for each provider-backed tool module.
- Frontend: 80% of dashboard/auth/settings critical state logic; 100% of protected route and account deletion decisions.
- API endpoints: every route has at least one success test and one negative test.
- Database: every migration and trigger is exercised from a clean database.
- Security: every protected route has unauthenticated and cross-owner tests.
- Browser: all critical public/auth/dashboard/support/settings journeys have one Playwright test.

Coverage should not replace scenario quality, but it helps ensure test files are not merely superficial.

## 13. Priority Implementation Order

### P0 — release blockers

1. Authentication and cross-owner protection.
2. Session, message, and account deletion ownership.
3. OAuth callback/state/token storage and disconnect behavior.
4. Voice API limits and no-speech behavior.
5. Gmail/Calendar destructive action confirmation.
6. Avatar quota boundary and exactly-once session-ending behavior.
7. Database migrations, triggers, cascades, and constraints.
8. Secret exposure and debug endpoint restrictions.

### P1 — core functionality

1. Session CRUD and title behavior.
2. Voice STT/agent/TTS pipeline.
3. Root/sub-agent delegation and tool routing.
4. Gmail full operation suite.
5. Calendar full operation suite.
6. Frontend dashboard and protected routes.
7. Cross-agent workflows.
8. Supabase Edge Functions.

### P1 — reliability

1. Provider outage handling.
2. Retry/idempotency behavior.
3. Orphan cleanup and quota recomputation.
4. Concurrent writes and race tests.
5. Container startup and health checks.

### P2 — quality and performance

1. Benchmark suite.
2. Accessibility and browser matrix.
3. Agent quality/evaluation benchmarks.
4. Load and sustained-running tests.
5. Responsive and visual UI tests.

## 14. Canonical Test Fixtures and Naming

Create stable fixtures with names such as:

- `test_user_email_connected`
- `test_user_calendar_connected`
- `test_user_disconnected`
- `test_user_expired_tokens`
- `test_user_avatar_available`
- `test_user_avatar_exhausted`
- `test_session_active`
- `test_session_ended`
- `test_message_voice`
- `test_message_assistant`
- `test_gmail_message_multipart`
- `test_gmail_thread`
- `test_calendar_event`
- `test_calendar_event_dst`

Use test IDs consistently:

- `U-*` for unit tests;
- `I-*` for integration tests;
- `E2E-*` for browser journeys;
- `SEC-*` for security tests;
- `RES-*` for resilience tests;
- `MIG-*` for migrations;
- `A11Y-*` for accessibility;
- `B-*` for benchmarks.

## 15. Minimum Release Gate

Before a release is approved, require all P0 tests to pass, 100% of public/API route success and negative test coverage, clean migrations on a disposable database, successful critical Playwright journeys, no critical/high dependency findings, no plaintext OAuth tokens in storage, no admin credentials in browser bundles/logs, and documented benchmark results with no severe regression from the established baseline.

The suite should also verify one resolved quota contract across database, backend, frontend, documentation, and error messages; the current repository should not proceed while the 15-minute implementation and 20-minute documentation conflict remains unresolved.
