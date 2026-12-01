# Oprina Project Component Analysis

**Prepared:** 2026-11-30  
**Scope:** Repository structure, runtime architecture, major components, important functionality, integrations, data flows, configuration, deployment, testing, security, and operational considerations.

---

## 1. Executive Summary

Oprina is a voice-first conversational productivity platform that combines:

- a React and TypeScript web client;
- a FastAPI REST backend;
- Google ADK agents hosted through Vertex AI;
- Gmail and Google Calendar integrations;
- Google Cloud Speech-to-Text and Text-to-Speech;
- HeyGen streaming avatars with a static-avatar fallback;
- Supabase authentication and PostgreSQL storage; and
- Supabase Edge Functions for support, account deletion, and transactional email.

The system is organized around a chat-session lifecycle. A user authenticates through Supabase, starts or resumes a chat session, speaks or types a request, and receives a persisted response from an AI agent. The root agent delegates Gmail and Calendar work to specialized sub-agents. OAuth-connected Gmail and Calendar credentials allow those sub-agents to call the relevant Google APIs on behalf of the user.

The primary production chain is:

```text
React frontend
  -> Supabase Auth for identity and JWT
  -> FastAPI backend
  -> Vertex AI deployed ADK agent
  -> Email agent or Calendar agent
  -> Gmail / Google Calendar APIs
  <- agent response
  <- Google Cloud TTS or original text
  <- frontend conversation and avatar

Supabase PostgreSQL persists users, sessions, messages,
OAuth fields, avatar quota, and avatar sessions.
```

The repository contains both production-oriented code and useful local-development alternatives. It also contains signs of incremental feature development, including duplicate local and deployed tool implementations, fallback behavior, extensive debugging endpoints, and documentation that is not fully synchronized with the implementation. The key inconsistencies are called out in this document rather than hidden by a high-level summary.

---

## 2. System Goals and Functional Scope

### 2.1 Core User Goals

Oprina is designed to help an authenticated user:

1. have natural text or voice conversations;
2. retrieve, summarize, compose, send, reply to, and organize Gmail messages;
3. inspect, create, update, and delete Google Calendar events;
4. coordinate cross-service tasks such as scheduling a meeting and sending an invitation;
5. continue conversations through persistent chat sessions;
6. interact with a realistic streaming avatar or a static fallback;
7. connect and disconnect Gmail and Google Calendar through Google OAuth; and
8. manage profile, security, support, and account settings.

### 2.2 Supported Interaction Modes

- **Typed chat:** A text request can be sent through the voice endpoint or existing text-agent paths.
- **Voice chat:** Browser microphone audio is encoded as WebM and sent to FastAPI for STT, agent processing, TTS, and persisted conversation output.
- **Streaming avatar:** HeyGen supplies a live talking-avatar experience.
- **Static avatar:** An avatar image supplies a quota-free fallback and can be used while streaming is unavailable or exhausted.
- **Direct text pages and controls:** The frontend includes public, authentication, support, settings, dashboard, and legal experiences.

### 2.3 User Classes

- **Public visitor:** Can view marketing content, authentication pages, terms/privacy, get-started information, and public contact support.
- **Authenticated user:** Can access the dashboard, sessions, profile settings, OAuth connections, account settings, voice interaction, and avatar features.
- **Support recipient:** Receives contact-form notifications through the Supabase Edge Function and Resend.
- **Administrator/deployment operator:** Deploys the agent, manages environment variables, applies migrations, and monitors service health.

---

## 3. Major Components

## 3.1 Frontend Application

**Location:** `frontend/`  
**Primary technologies:** React 18, TypeScript, Vite, React Router, Supabase JS, HeyGen Streaming Avatar SDK, Tailwind CSS, and custom CSS.

### 3.1.1 Purpose

The frontend is the user-facing presentation and interaction layer. It manages authentication state, routing, protected pages, chat sessions, microphone capture, conversation rendering, avatar presentation, OAuth redirects, profile settings, account operations, support forms, and quota display.

### 3.1.2 Important Functionality

#### Routing and application shell

- Configures browser routes in `frontend/src/App.tsx`.
- Public routes include home, login, signup, password recovery/reset, terms, privacy, confirmation, thank-you, contact, and get-started pages.
- Protected routes include dashboard, support, and settings.
- `/settings` has nested profile, connected-app, and account subroutes.
- `/settings` redirects by default to `/settings/profile`.

#### Authentication state

- Implemented with `AuthProvider` in `frontend/src/context/AuthContext.tsx`.
- Uses Supabase email/password sign-in and sign-up.
- Uses Supabase Google OAuth for login and signup.
- Tracks the active Supabase user and loads a backend profile through `/api/v1/user/me`.
- Provides login, signup, Google authentication, logout, and display-name update operations.
- Sends a welcome email through the Supabase `resend-email` function after qualifying sign-in events.
- Clears local display-name state during logout.

#### Protected navigation

- `ProtectedRoute` prevents unauthenticated access to dashboard and settings routes.
- `Sidebar` provides session navigation, new-chat actions, session rename/delete controls, settings navigation, logout, and profile presentation.
- Authenticated and unauthenticated navigation components provide different public/dashboard menus.

#### Dashboard and conversation experience

- `DashboardPage` is the central application screen.
- It creates, lists, selects, deletes, and reloads chat sessions.
- It loads and renders conversation history.
- It maintains listening, speaking, mute, processing, recording, retry, and error state.
- It provides both streaming and static avatar modes.
- It tracks the active HeyGen session, avatar readiness, quota state, retry state, switching lock periods, and session-ending guards.
- It can automatically create a session if none exists.

#### Microphone and voice recording

- Uses the browser `MediaRecorder` API.
- Requests a microphone stream with audio feedback and echo-suppression-related constraints.
- Records WebM audio for backend-compatible speech processing.
- Handles audio chunk assembly and recorder lifecycle.
- Stops recording and sends a multipart voice request to `/api/v1/voice/message`.
- Accepts a transcription, agent text response, and optional base64 MP3 response.
- Plays returned audio and synchronizes avatar speaking state.
- Handles no-speech and other processing errors with user-visible states.

#### Streaming avatar

- `HeyGenAvatar` wraps `@heygen/streaming-avatar`.
- Requests a HeyGen session token from FastAPI.
- Creates a high-quality streaming avatar session.
- Handles stream-ready, start-talking, stop-talking, and disconnect events.
- Binds the HeyGen media stream to a `<video>` element.
- Exposes an imperative `speak(text)` method.
- Registers the avatar session with backend quota/session tracking.
- Ends backend tracking and calls HeyGen cleanup when unmounted or stopped.

#### Static avatar fallback

- `StaticAvatar` fetches avatar metadata and preview images through `staticAvatarAPI`.
- It prefers `VITE_HEYGEN_AVATAR_ID` and falls back to a second avatar ID.
- It simulates listening and speaking visual states.
- It does not consume a HeyGen streaming session.
- It provides retry and error UI for image loading.

#### Session UI

- `Sidebar` displays conversation history and timestamps.
- Sessions can be created, renamed, selected, and deleted.
- Session titles are loaded from backend and can be edited inline.
- Message counts are used in session summaries.

#### Conversation UI

- `ConversationDisplay` renders role-based user and assistant messages.
- It presents processing, error, and conversation state.
- It can expose or integrate audio controls supplied by the dashboard.

#### Avatar quota UI

- `QuotaDisplay` retrieves remaining avatar streaming time.
- It shows usage and remaining percentage.
- It refreshes after avatar session start/end and avatar-mode changes.
- The dashboard may switch automatically to static mode if streaming quota is exhausted.

#### OAuth connection UI

- `ConnectedAppsSettings` retrieves Gmail and Calendar connection status.
- It initiates Google OAuth through backend-generated authorization URLs.
- It disconnects Gmail or Calendar via authenticated API requests.
- It displays the connected Google account email where available.

#### Account and profile UI

- Profile settings edit full name, preferred name, work type, and AI preferences.
- Account settings can change password and initiate account deletion.
- Account deletion invokes the Supabase `delete-user` Edge Function with authorization verification.

#### Public and support pages

- Landing, get-started, contact, terms, and privacy pages provide informational flows.
- Public contact submissions call a Supabase Edge Function.
- Authenticated support uses a separate support page.
- Email confirmation and thank-you pages support signup flows.

### 3.1.3 Frontend Assets and Styling

- Vite serves the application and handles environment-variable injection.
- Tailwind is configured for utility styling.
- Custom CSS files exist in `frontend/src/styles/` and `App.css` / `index.css`.
- Lucide React supplies icons.
- `GmailPanel` exists as a component for email-oriented UI, although the main dashboard principally presents a conversation-first experience.

### 3.1.4 Frontend API Boundaries

The frontend calls:

- Supabase directly for authentication and Edge Functions;
- FastAPI for sessions, voice, user, OAuth, avatar, and health operations;
- Google/HeyGen only indirectly, primarily through FastAPI for session tokens and avatar quota tracking; and
- static-avatar metadata endpoints or APIs through utility code.

### 3.1.5 Frontend Important Environment Variables

- `VITE_BACKEND_URL`
- `VITE_SUPABASE_URL`
- `VITE_SUPABASE_ANON_KEY`
- `VITE_HEYGEN_API_KEY` / HeyGen API-related variables
- `VITE_HEYGEN_AVATAR_ID`
- static-avatar feature flags
- cache and debug avatar flags

---

## 3.2 FastAPI Backend

**Location:** `backend/app/`  
**Framework:** FastAPI/Pydantic  
**Runtime:** Uvicorn, Docker/Cloud Run-oriented  
**Architecture style:** API routes -> dependency injection -> services -> repositories -> Supabase; external integrations are isolated behind services or integration clients.

### 3.2.1 Application Entry Point

`backend/app/main.py` performs:

- settings initialization;
- structured logger initialization;
- CORS configuration;
- exception handling for HTTP, validation, and unexpected errors;
- router registration; and
- startup/shutdown lifecycle management for the background token-refresh service.

The application exposes versioned routes under `/api/v1` and root health routes. It publishes OpenAPI at `/docs` and ReDoc at `/redoc`.

### 3.2.2 Configuration Management

`backend/app/config.py` uses Pydantic Settings and environment variables. It defines:

- application title and environment values;
- host, port, and CORS origins;
- Supabase URL, anonymous key, service key, and JWT secret;
- Vertex AI agent resource ID and cloud project/location;
- HeyGen API settings;
- Google OAuth client credentials and redirect URI;
- Gmail and Calendar OAuth scope lists;
- frontend and backend URLs;
- Google application credentials;
- voice limits and defaults;
- JWT settings;
- rate-limit settings;
- background-task intervals;
- encryption key; and
- log level.

Configuration defaults in some areas are development-oriented. In production they should be overridden and secrets kept outside source control.

### 3.2.3 API Endpoint Groups

#### Health endpoints

- Basic ping endpoint.
- General health status.
- Detailed health status with dependency/schema checks.
- External Supabase diagnostic endpoints.

#### Authentication endpoints

- Register.
- Login.
- Logout.
- Validate token.
- Deactivate account.

The implemented frontend currently relies primarily on Supabase Auth and the Supabase JWT validation dependency, with backend compatibility endpoints retained for legacy or direct API use.

#### User endpoints

- Get current profile.
- Update current profile.
- Change password.
- Backend user synchronization and profile data access.

#### Session endpoints

- Create session.
- List user sessions.
- Get session details.
- Update title.
- Delete session.
- Retrieve chronological messages.
- End session.
- Regenerate or auto-generate title.

Session creation attempts to create a Vertex AI agent session and links the Vertex session ID to the Supabase session. Vertex integration failure is non-fatal: a local/database chat session can still be created.

#### Voice endpoints

- `/voice/message`: complete microphone-to-response workflow.
- `/voice/transcribe`: speech-to-text-only debugging or utility endpoint.
- `/voice/synthesize`: text-to-speech-only utility endpoint.

Important protections include:

- audio upload MIME validation;
- 10 MB upload limit;
- text limit;
- no-speech detection;
- structured stage-aware voice errors.

#### OAuth endpoints

- Generate Gmail connect authorization URL.
- Generate Calendar connect authorization URL.
- Disconnect an OAuth service.
- Retrieve Gmail/Calendar connection status.
- Initiate Google login/signup flows.
- Handle OAuth callback.
- Return OAuth configuration status.
- Report OAuth and background-service health.

OAuth tokens are encrypted before storage and refreshed by background maintenance.

#### Avatar endpoints

- Get user quota status.
- Check whether a new avatar session is permitted.
- Start avatar-session tracking.
- End avatar-session tracking.
- Get session status.
- List user avatar sessions.
- Cleanup orphaned or long-running sessions.
- Generate a HeyGen token.
- Report avatar-service health.

The API uses a 900-second / 15-minute enforced quota in implementation and database constraints. Some UI text and comments still refer to a 20-minute lifetime quota, so this mismatch is a production risk.

#### Supabase test endpoints

- Test connection.
- Validate a supplied token.
- Retrieve authenticated user information.
- Test optional authentication.
- Manually test a raw token.

These appear primarily diagnostic and should be guarded or removed in hardened production environments.

### 3.2.4 Dependency Injection

`backend/app/api/dependencies.py` supplies:

- database client;
- repository dependencies;
- service dependencies;
- Supabase JWT authentication;
- required and optional current-user resolution; and
- synchronization of a Supabase Auth user into the backend `users` table.

This is a key integration bridge: frontend identity comes from Supabase, while backend application entities use the same UUID and repository pattern.

### 3.2.5 Authentication and Authorization

- Protected API dependencies use HTTP Bearer tokens.
- Supabase token validation calls the Supabase Auth API first.
- It falls back to manual JWT decoding using `SUPABASE_JWT_SECRET`.
- Supabase user metadata is mapped into backend profile fields.
- The backend creates a mirrored backend user on first authenticated use.
- Session ownership is checked by comparing `session.user_id` to the authenticated user ID.
- Avatar endpoints authenticate and track quota per user.

Important limitations:

- Some endpoint code accepts legacy JWT authentication while the main Supabase dependency is used for the active flows.
- Secrets and encryption-key configuration must be consistent across instances.
- OAuth state generation exists, but production must validate state and redirect behavior carefully.

### 3.2.6 Backend Service Layer

#### AgentService

Coordinates the deployed Vertex agent and local message persistence:

- creates linked local/Vertex sessions;
- persists user and assistant messages;
- sends text to a Vertex session;
- processes streaming events;
- stores complete streamed responses;
- updates session activity; and
- generates session titles from the first message.

#### VoiceService

Chains STT, agent processing, and TTS:

- transcribes audio;
- rejects empty or no-speech input;
- sends transcript to `AgentService`;
- optionally synthesizes the agent response;
- stores voice metadata; and
- handles title generation for first voice messages.

#### UserService

Coordinates profile operations and backend user management. It wraps repository behavior and should remain the place for user-level validation and business rules.

#### GoogleOAuthService

- creates Gmail and Calendar authorization URLs;
- supports separate login/signup state purposes;
- exchanges authorization codes for tokens;
- retrieves Google identity data;
- stores separate encrypted Gmail and Calendar tokens;
- reports connection status;
- disconnects services; and
- refreshes access tokens.

#### AvatarService

- checks and exposes quota;
- starts and ends tracked sessions;
- computes session status and remaining quota;
- cleans orphaned sessions; and
- signals when frontend behavior should switch from streaming to static mode.

#### BackgroundTokenService

- runs in a daemon thread from FastAPI startup;
- refreshes Gmail and Calendar tokens nearing expiration;
- refreshes at a configured interval;
- executes periodic OAuth cleanup;
- tracks successful and failed refresh counts; and
- exposes runtime statistics.

### 3.2.7 Speech Integrations

#### Speech-to-Text

- Uses Google Cloud Speech-to-Text.
- Supports WebM/Opus, Ogg/Opus, MP3, WAV, FLAC mappings.
- Enables punctuation and enhanced recognition.
- Uses asynchronous thread-executor calls.
- Limits uploads to 10 MB.
- Falls back to an unavailable placeholder rather than a real third-party transcription if Speech is not configured.

#### Text-to-Speech

- Uses Google Cloud Text-to-Speech.
- Uses `en-US-Neural2-F` by default.
- Uses MP3 output.
- Supports speaking-rate adjustment.
- Falls back to empty audio plus a warning if TTS is unavailable.

### 3.2.8 Vertex Agent Integration

`VertexAgentClient` obtains a deployed agent engine by resource ID. It:

- initializes `agent_engines.get(...)`;
- creates remote sessions by Supabase user ID;
- attempts to initialize session state;
- sends or streams `stream_query` messages;
- extracts and combines response event text;
- optimizes response text for voice; and
- may use the Vertex-hosted Gen AI client for voice optimization.

The implementation contains graceful fallback behavior for session-state update methods, but response event parsing may vary across ADK SDK event shapes.

### 3.2.9 Repository and Data Access Layer

Repositories use Supabase Python clients and the repository pattern:

- `UserRepository`: CRUD, profile, deactivation, password hash, preferences, and last activity.
- `SessionRepository`: create, update, list, link Vertex sessions, end/delete, and generate titles.
- `MessageRepository`: insert and query ordered conversation messages, counts, voice messages, and history.
- `AvatarRepository`: quota, active sessions, session lifecycle, orphan cleanup, and usage.
- `TokenRepository`: token-oriented storage/repository support, even though OAuth token fields are currently also handled through user JSON columns.

Database writes use UTC timestamps and Supabase's server/client APIs rather than direct SQLAlchemy connections even though SQLAlchemy and asyncpg appear in dependencies.

---

## 3.3 Google ADK / Oprina Agent System

**Location:** `oprina/`  
**Framework:** Google Agent Development Kit  
**Model:** Gemini 2.0 Flash in the root and sub-agents  
**Deployment:** Vertex AI Reasoning Engine / Agent Engine

### 3.3.1 Root Agent

`oprina/agent.py` declares `root_agent` named `oprina`.

The root agent:

- uses Gemini 2.0 Flash;
- owns the primary user-facing instructions;
- delegates Gmail tasks to `email_agent`;
- delegates Calendar tasks to `calendar_agent`;
- answers basic date/time questions directly;
- coordinates cross-service workflows;
- asks for setup if Gmail or Calendar is unavailable;
- emphasizes confirmation before sends and replies;
- prefers voice-friendly wording and short responses; and
- maintains the distinction between general information queries and calendar operations.

### 3.3.2 Email Sub-Agent

`oprina/sub_agents/email/agent.py` uses the email tool collection and an email-specific instruction prompt.

Important capabilities:

- list and search Gmail messages;
- read an individual message;
- send, reply, and confirm before sending;
- summarize message content;
- analyze sentiment;
- extract action items;
- generate professional or requested-style replies;
- generate emails from intent;
- create, list, send, and delete drafts;
- manage labels;
- star/unstar and mark/unmark important;
- mark/unmark spam;
- mark as read;
- archive and delete;
- get and modify threads;
- list attachments; and
- retrieve Gmail profile data.

The tool collection is implemented in `oprina/tools/gmail.py` as ADK `FunctionTool` objects. The repository also has `oprina/tools_local/gmail.py`, likely a local-development copy of a similar implementation.

### 3.3.3 Calendar Sub-Agent

`oprina/sub_agents/calendar/agent.py` uses Calendar tools and calendar-specific prompt instructions.

Important capabilities:

- create calendar events;
- list events over a date range;
- update events;
- delete events;
- find events by summary;
- resolve date/time expressions into API-compatible values;
- retrieve calendar timezone settings;
- format event output for voice and text; and
- support primary or named calendar IDs.

### 3.3.4 Tool Authentication

`oprina/tools/auth_utils.py` resolves the ADK session user ID and retrieves OAuth credentials.

Its responsibilities include:

- extracting user ID from tool context;
- retrieving encrypted token data from Supabase;
- decrypting access and refresh tokens;
- refreshing credentials when needed;
- constructing Gmail and Calendar API services; and
- caching services per user in process memory.

The local setup scripts provide separate desktop OAuth credentials and token pickles for local agent execution. Production deployed-agent tools expect the lightweight token service and backend/Supabase configuration to supply per-user credentials.

### 3.3.5 Shared Agent State

`oprina/common/session_keys.py` defines namespaced session-state keys for:

- persistent user identity and preferences;
- current and previous email results;
- message position-to-ID mappings;
- sent/replied/drafted/archived/deleted message state;
- AI summaries, sentiment, tasks, and generated replies;
- labels, stars, importance, spam, threads, and attachments;
- current calendar events;
- created, updated, and deleted events;
- active workflows and cross-agent transfers; and
- meeting and email-processing follow-up state.

`oprina/common/utils.py` provides:

- tool-context validation;
- agent activity updates;
- timestamp formatting;
- nested-value retrieval;
- string truncation;
- preference access/update;
- workflow start/update/query;
- cross-agent data transfer;
- and tool execution logging.

### 3.3.6 Cross-Agent Workflows

`oprina/tools/workflows.py` contains orchestration logic for:

- scheduling a meeting and sending an email invitation;
- finding availability, creating an event, and notifying an attendee;
- processing email deadlines and scheduling relevant calendar time;
- coordinating an email reply and a meeting; and
- tracking intermediate workflow state in agent context.

These workflows demonstrate intended cross-agent behavior. The root prompt also instructs the root agent to coordinate email and calendar sub-agents for combined requests.

### 3.3.7 Setup Utilities

- `setup_gmail.py` performs desktop OAuth setup for Gmail.
- `setup_calendar.py` performs desktop OAuth setup for Calendar.
- Setup scripts generate local token files for local ADK Web testing.
- They direct a browser through Google OAuth consent and save credentials locally.

The deployed agent is not intended to depend on those local token files; it should retrieve per-user tokens from Supabase.

### 3.3.8 Evaluation and Testing

- Unit tests target Gmail tool functions and Calendar tool functions.
- Mocking tests cover tool inputs and error behavior.
- Agent behavior tests evaluate prompt/tool routing patterns.
- `oprina/eval/test_eval.py` runs Google ADK AgentEvaluator scenarios:
  - email workflows with 3 runs;
  - calendar workflows with 3 runs; and
  - cross-agent workflows with 2 runs.
- Evaluation JSON files contain scenario datasets.

The test suite is strongly focused on agent and tool behavior, while backend tests cover integration and database/audit concerns.

---

## 3.4 Supabase Database and Authentication

**Location:** `backend/migrations/`, `supabase/`  
**Technologies:** PostgreSQL, Supabase Auth, Supabase REST, SQL functions/triggers, Edge Functions.

### 3.4.1 Authentication Role

Supabase Auth provides:

- email/password registration and sign-in;
- email confirmation flows;
- password reset;
- Google OAuth sign-in;
- JWT issuance and session state;
- account deletion through an admin Edge Function;
- frontend authentication state; and
- backend Bearer-token validation.

Supabase JWTs bridge frontend and backend. The backend mirrors authenticated users into its own `users` table.

### 3.4.2 Core Application Schema

The backend migrations define:

#### `users`

Stores:

- Supabase-compatible UUID;
- email and optional password hash;
- full, preferred, and display names;
- avatar URL;
- work type;
- AI preferences;
- arbitrary JSON preferences;
- timezone and language;
- active and verified flags;
- Google/Microsoft OAuth flags;
- activity timestamps;
- OAuth Google user ID;
- Gmail and Calendar token JSON;
- Google profile JSON; and
- created/updated timestamps.

#### `sessions`

Stores:

- owner user ID;
- Vertex AI session ID;
- status such as active, ended, or deleted;
- display title;
- creation, update, and last-activity timestamps; and
- cascading ownership behavior.

#### `messages`

Stores:

- session and user IDs;
- user or assistant role;
- text content;
- text/voice source type;
- voice metadata JSON;
- ordered message index; and
- creation timestamp.

Database triggers:

- automatically assign the next message index;
- update session activity after insertion; and
- preserve chronological ordering.

#### OAuth fields

Gmail and Calendar credentials are stored as JSON in the user record. The JSON includes access token, refresh token, expiry, scopes, connection timestamp, and connected email. Token values are intended to be encrypted at rest.

#### Avatar quota

`user_avatar_quotas` stores:

- one quota record per user;
- total seconds used;
- quota-exhausted flag; and
- updated timestamps.

The database constraint and RPC logic currently calculate against 900 seconds, or 15 minutes. Comments in several files inconsistently say 20 minutes.

#### Avatar sessions

`avatar_sessions` stores:

- owner user;
- HeyGen session ID;
- start and end timestamps;
- calculated duration;
- status;
- avatar name;
- optional error message; and
- timestamps.

Database functions:

- end active sessions;
- calculate duration;
- add usage to quota;
- mark timeout or error;
- find active sessions; and
- clean orphaned sessions.

### 3.4.3 Backend Migration Coverage

The migrations include:

1. UUID/PostgreSQL extensions;
2. users;
3. sessions;
4. messages;
5. OAuth columns and token functions;
6. avatar quota; and
7. avatar sessions.

Indexes support ownership, status, activity, OAuth lookup, message order, and avatar usage queries.

### 3.4.4 Supabase Contact Schema

A separate migration creates:

- `case_counter`, which tracks sequential support-case IDs; and
- `contact_submissions`, which stores support name, email, phone, subject, message, and case ID.

This schema appears to support support tracking, although the contact Edge Function in the current code primarily generates a timestamp-based case ID and may not yet persist through this migration in every path.

### 3.4.5 Supabase Edge Functions

#### Contact form

- Handles CORS preflight.
- Validates name, email, and message.
- Generates a support case identifier.
- Sends a support notification through Resend.
- Sends a confirmation email to the submitter.
- Returns success/failure JSON.

#### Delete user

- Verifies a Bearer token through Supabase Auth.
- Ensures the requested user ID equals the authenticated ID.
- Deletes mirrored/custom user data.
- Deletes user avatar/session/message data.
- Uses the Supabase admin client to delete the auth account.

#### Resend welcome email

- Invoked after a qualifying authentication event.
- Sends a branded welcome email through Resend.
- Uses a site URL environment variable and local fallback URL.

### 3.4.6 Supabase RLS and Isolation

The repository documentation describes service-role and anonymous-key access, and RLS for isolation. The actual application frequently uses the service-role key in backend operations, which intentionally has elevated access. Correct operation therefore requires that repository queries include explicit ownership conditions and that service-role credentials remain protected.

---

## 3.5 Vertex Deployment and Agent Hosting

**Location:** `vertex-deployment/`

### 3.5.1 Deployment Script

`vertex-deployment/deploy.py` provides command-line operations for:

- creating/deploying the `AdkApp`;
- deleting deployments;
- listing deployments;
- creating, listing, and retrieving sessions;
- sending test messages;
- testing token-service integration; and
- running post-deployment smoke tests.

It wraps `root_agent` using `reasoning_engines.AdkApp` and enables tracing.

### 3.5.2 Deployment Environment

The deployment passes environment values for:

- Supabase URL and keys;
- Google OAuth credentials;
- encryption key;
- Cloud staging bucket; and
- Google project and location configuration.

Vertex deployment dependencies are intentionally lightweight and include the ADK, agent engines, Google auth libraries, API client libraries, Gen AI, cryptography, and HTTP support. The deployment comments indicate an earlier Supabase dependency conflict was removed.

### 3.5.3 Deployment Lifecycle

A deployment should:

1. authenticate to Google Cloud;
2. initialize Vertex AI with project/location/bucket;
3. wrap the root agent in `AdkApp`;
4. deploy reasoning-engine resources;
5. capture and store the reasoning-engine resource ID;
6. configure `VERTEX_AI_AGENT_ID` in the backend; and
7. run session and message smoke tests.

### 3.5.4 Runtime Session Model

Vertex sessions are user-scoped and have initial state including:

- `user:id`;
- backend URL;
- session type;
- Gmail connection state; and
- Calendar connection state.

The backend stores the resulting Vertex session ID alongside the Supabase session ID.

---

## 3.6 Containerization and Hosting

### 3.6.1 Backend Docker Image

`Dockerfile`:

- starts from `python:3.11-slim`;
- installs compiler/system utilities and curl;
- installs `requirements.txt`;
- copies `backend/app/` to `/app/app/`;
- sets `PYTHONPATH`;
- listens on port 8080; and
- runs Uvicorn.

It contains a Docker health check against `/api/v1/health/ping`.

### 3.6.2 Frontend Hosting

The frontend is Vite-built static web content. `frontend/vercel.json` exists for Vercel-oriented routing or deployment behavior.

The architecture documentation anticipates Vercel/Netlify-style static hosting with CDN distribution, with FastAPI on Cloud Run and Vertex AI for agent logic.

### 3.6.3 Express Helper Server

`frontend/server.js` is a separate Node/Express helper that exposes a HeyGen token endpoint and test/health routes on port 3001.

It may be useful for direct frontend/HeyGen development, but the primary FastAPI backend already provides `/api/v1/avatar/token`, so deployment documentation and runtime configuration should decide which token path is authoritative.

---

## 3.7 Documentation and Developer Assets

The repository contains multiple documentation layers:

- root README and architecture overview;
- backend setup and API documentation;
- frontend setup and feature guide;
- Oprina agent documentation;
- Vertex deployment guide;
- Supabase setup guide;
- local setup and self-hosting guides;
- architecture diagrams and product images;
- evaluation documentation;
- backend test scripts; and
- agent unit tests.

### 3.7.1 Documentation Functionality

These documents explain:

- prerequisites;
- environment setup;
- Google OAuth configuration;
- database migration application;
- local ADK testing;
- Vertex deployment;
- frontend and backend start commands;
- production/self-hosting considerations; and
- troubleshooting.

Some README text is aspirational or stale in relation to the implementation, especially regarding avatar quota, available route names, database access, and the separation of static versus streaming avatar behavior.

---

## 3.8 Testing and Quality Assurance

### 3.8.1 Backend Tests

`backend/tests/` includes:

- Supabase authentication tests;
- OAuth integration tests;
- database audit tests;
- and debug configuration checks.

These tests validate database connectivity, schema expectations, authentication behavior, OAuth integration assumptions, and environment setup.

### 3.8.2 Agent Unit Tests

`oprina/tests/unit/` includes:

- Gmail tool tests;
- Calendar tool tests;
- agent behavior tests;
- integration-style tool tests; and
- mocked Google API cases.

### 3.8.3 ADK Evaluation Tests

`oprina/eval/test_eval.py` and JSON datasets evaluate email, Calendar, and cross-agent behavior using `AgentEvaluator`.

### 3.8.4 Frontend Validation

The frontend package includes TypeScript, ESLint, Vite build, and preview scripts. There is no extensive dedicated frontend test framework in the package configuration; validation is mainly compile/build and runtime-level.

### 3.8.5 API Documentation and Smoke Testing

FastAPI provides interactive Swagger and ReDoc interfaces. Health endpoints and OAuth/avatar debug endpoints also support smoke testing.

---

## 4. Important Runtime Data Flows

## 4.1 Authentication Flow

```text
1. User submits credentials or Google OAuth in React.
2. Supabase Auth validates identity and returns a JWT session.
3. React stores the session in the Supabase client.
4. React sends the access token as a Bearer token to FastAPI.
5. FastAPI validates the token through Supabase or the JWT secret.
6. FastAPI resolves or creates the mirrored user in the users table.
7. Protected endpoint uses the resulting user ID for ownership and quota checks.
```

## 4.2 Text/Voice Request Flow

```text
1. Browser starts MediaRecorder and captures WebM audio.
2. React sends multipart audio to /api/v1/voice/message.
3. VoiceService validates and sends bytes to Google STT.
4. STT produces a transcript and confidence value.
5. AgentService stores the user message in the session.
6. AgentService sends transcript to the linked Vertex session.
7. Vertex root agent determines whether email, calendar, or direct response is needed.
8. Specialized sub-agent invokes Gmail/Calendar tools using the per-user OAuth credentials.
9. Vertex agent produces a response; backend extracts and optionally voice-optimizes event text.
10. AgentService stores the assistant message.
11. VoiceService optionally calls Google TTS.
12. FastAPI returns transcript, text response, and base64 MP3 metadata.
13. React updates conversation state and can play audio or speak through HeyGen.
```

## 4.3 Session Persistence Flow

```text
React calls POST /sessions/create
  -> FastAPI creates database session
  -> AgentService creates Vertex session
  -> session is linked to vertex_session_id

Each message
  -> MessageRepository inserts user message
  -> database sets message_index
  -> database updates session last_activity_at
  -> AgentService inserts assistant message
  -> database updates session activity again

Session details and history
  -> repositories verify ownership/list ordered messages
  -> React sidebar and conversation UI render the result
```

## 4.4 Gmail and Calendar OAuth Flow

```text
1. Authenticated user chooses Connect Gmail or Connect Calendar.
2. Frontend calls a FastAPI OAuth connect endpoint.
3. Backend generates Google authorization URL and signed/purpose-specific state.
4. Browser redirects to Google consent.
5. Google redirects to FastAPI callback with code and state.
6. Backend exchanges code for access/refresh tokens and Google profile data.
7. Backend encrypts and stores service-specific token JSON on the user record.
8. A background job evaluates expiry and refreshes expiring tokens.
9. Deployed agent tools resolve OAuth credentials for the user ID.
10. Gmail/Calendar APIs execute authorized operations.
```

## 4.5 Avatar Session and Quota Flow

```text
1. Dashboard checks whether streaming is allowed.
2. React requests a HeyGen token from FastAPI.
3. FastAPI calls HeyGen's streaming token endpoint.
4. React creates the HeyGen streaming avatar.
5. Dashboard notifies FastAPI of the HeyGen session ID.
6. AvatarService creates a tracked avatar session and checks quota.
7. Polling/status logic observes active session duration.
8. Stopping/unmounting notifies FastAPI to end the session.
9. Database RPC calculates duration and updates lifetime quota usage.
10. React refreshes quota and switches to static mode if quota is exhausted.
```

## 4.6 Support Contact Flow

```text
Public or authenticated React form
  -> Supabase Edge Function contact-form
  -> validate payload
  -> generate case ID
  -> send support notification with Resend
  -> send submitter confirmation
  -> return success or error
```

---

## 5. Security and Privacy Analysis

### 5.1 Positive Security Features

- Supabase JWT validation for backend API authentication.
- Explicit session ownership checks.
- OAuth token encryption utility before storage.
- Service-role credentials used server-side rather than browser-side.
- CORS configuration in FastAPI and Edge Functions.
- Account deletion authorization verifies that user ID equals JWT identity.
- Upload limits for voice audio and text synthesis limits.
- Database foreign keys and cascading deletes.
- Avatar quota limits and active-session cleanup.
- Separate scopes for Gmail and Calendar OAuth.

### 5.2 Security Risks and Hardening Needs

1. **Secret handling:** `.env` files and credentials must never be committed. Ensure all API keys and encryption keys differ per environment.
2. **Supabase service-role access:** backend and Edge Functions should use the service role only for server/admin operations. Broad service-role use weakens RLS boundaries.
3. **OAuth state validation:** state should be unambiguous, time-bounded, and strictly validated in production.
4. **Quota text mismatch:** code implements 15 minutes but comments and user messages say 20. Decide one quota and align UI, service, migration, and errors.
5. **Debug endpoints:** Supabase test routes and debug response detail can expose configuration or identity details; restrict or remove them in production.
6. **Exception response detail:** the general error handler can expose exception text and paths. Limit production error bodies.
7. **Legacy JWT branch:** both Supabase and application JWT concepts exist. Consolidate authentication to reduce ambiguity.
8. **OAuth token fallback/cleanup:** token cleanup should not remove usable refresh tokens accidentally and must verify expiry-aware refresh behavior.
9. **Sensitive voice/agent logs:** tool and event logging can expose message content or credentials. Redact or control log retention.
10. **Account deletion completeness:** deletion must ensure all avatar quotas, OAuth fields, sessions, messages, and external records are removed or scheduled for deletion.
11. **Cross-origin and redirect allowlists:** production CORS and OAuth redirect values should be exact allowlists rather than broad wildcard patterns.
12. **Token exposure:** do not expose Supabase or Google keys to Vite unless they are intentionally public keys. Keep HeyGen and Google service secrets server-side.
13. **Prompt safety:** actions that send email or modify/delete calendar data should include confirmation and authorization checks in both prompt and service logic.
14. **Rate limiting:** settings define a limit, but endpoint-level or infrastructure-level enforcement should be verified.

### 5.3 Privacy Considerations

- Gmail messages and Calendar records are sensitive and should be retained only as required.
- Agent tools use Gmail and Calendar content dynamically; repository code may not need to store email content but it should protect session prompts and transcripts.
- Voice recordings are temporary in the request lifecycle unless explicitly retained in metadata or logs.
- OAuth tokens should be encrypted with a stable key and rotated if compromised.
- Support submissions include PII and should follow a retention policy.

---

## 6. Configuration and Environment Structure

### 6.1 Root and Backend Configuration

Important root/backend variables include:

- Google Cloud project, location, and staging bucket;
- Vertex AI agent resource ID;
- Supabase URL, anon key, service key, and JWT secret;
- Google OAuth client ID, secret, and callback URI;
- Gmail and Calendar scopes;
- HeyGen API key;
- frontend and backend URLs;
- encryption key;
- voice credentials; and
- background refresh intervals.

### 6.2 Frontend Configuration

Important Vite variables include:

- backend URL;
- Supabase URL and anonymous key;
- HeyGen API URL/key and avatar ID; and
- static-avatar, toggle, cache, and debug feature flags.

### 6.3 Development Versus Production

Development tends to use:

- localhost frontend and backend URLs;
- local `.env` files;
- static avatar fallback;
- gcloud application-default credentials or local service-account JSON;
- local ADK Web for agent testing.

Production tends to use:

- environment variables injected by Cloud Run/Vertex/Supabase;
- exact HTTPS origins;
- service accounts and Secrets Manager; and
- deployed Vertex agents and static hosting/CDN infrastructure.

---

## 7. Major Architectural Strengths

1. **Clear separation of concerns:** frontend, API, services, repositories, integrations, agent tools, and database migrations are separate.
2. **Specialized agent architecture:** Gmail and Calendar responsibilities are divided cleanly.
3. **Multimodal interaction:** text, voice, avatar, and fallback modes support multiple UX scenarios.
4. **Persistent sessions:** users can resume ordered chat history.
5. **Token bridge:** Supabase identity is mirrored into backend resources and passed to deployed agents.
6. **Voice-first orchestration:** STT, agent, TTS, and conversation persistence are centralized in a voice service.
7. **Quota and lifecycle tracking:** avatar streaming sessions are auditable and bounded.
8. **Cross-agent workflows:** meeting, deadline, and invitation workflows demonstrate service orchestration.
9. **Deployment tooling:** the repository includes deployment, migration, local setup, evaluation, and container artifacts.
10. **Graceful degradation:** Vertex, STT, TTS, and avatar integrations contain fallback or partial-failure behavior.

---

## 8. Architectural and Implementation Concerns

### 8.1 Avatar quota inconsistency

The repository uses both 15-minute and 20-minute descriptions. The implementation, database check, and max quota are aligned at 900 seconds / 15 minutes, while multiple comments and error messages claim 20 minutes. This can affect frontend expectations and tests.

### 8.2 Duplicate implementations

There are parallel implementations in:

- `oprina/tools/` and `oprina/tools_local/`;
- FastAPI avatar token endpoint and Express helper token endpoint;
- backend JWT and Supabase JWT flows; and
- local OAuth token files and deployed Supabase OAuth token storage.

These improve experimentation but increase maintenance and deployment risk. One authoritative implementation should be selected per environment.

### 8.3 Agent response event parsing

Vertex event shapes can differ by SDK version. `_process_response_events` and `_extract_text_from_event` require contract tests or integration fixtures to ensure text is not lost or concatenated incorrectly.

### 8.4 Streaming and title behavior

The backend AgentService and VoiceService both can generate titles from first messages, with some duplicated title logic. It should have one single title-generation path.

### 8.5 Contact form persistence

The contact Edge Function comments indicate database storage may be added later. The migration exists, but the current function excerpt emphasizes email delivery and timestamp case IDs rather than clearly inserting `contact_submissions`.

### 8.6 Static avatar mode

The static component fetches HeyGen avatar metadata and preview images, despite not starting a streaming session. This still creates a HeyGen/API dependency and may be avoidable with a local/cached asset.

### 8.7 Background service process model

A Python `schedule` thread inside FastAPI is process-local. On horizontally scaled Cloud Run instances, jobs are duplicated and process-local lifecycle behavior is not robust. Production should use Cloud Scheduler or another distributed job system.

### 8.8 Dependency breadth

`requirements.txt` is intentionally unpinned and omits or duplicates some concerns. Reproducible deployments need version locks and periodic security/dependency audits.

### 8.9 Test coverage by layer

Agent tests are substantial, but frontend tests and full end-to-end voice/avatar test coverage appear limited. There should be tests for:

- Supabase-to-FastAPI user synchronization;
- OAuth callbacks and state;
- STT file format variations;
- Vertex event parsing;
- session ownership;
- exact avatar quota;
- account deletion;
- static/streaming switching;
- and cross-browser MediaRecorder behavior.

### 8.10 Schema and table ownership

The backend and Supabase migrations manage overlapping concepts. There is no single migration orchestration system visible in the repository. Deployment should clearly specify the migration order and whether migrations are applied through Supabase CLI or the SQL Editor.

---

## 9. Deployment Component Checklist

### Frontend

- Configure Vite environment variables.
- Configure exact backend and Supabase CORS origins.
- Enable HTTPS and privacy/auth redirect URLs.
- Configure static avatar or streaming behavior.
- Deploy behind CDN/static hosting.

### Backend

- Build Docker image.
- Set port 8080/Cloud Run runtime port.
- Configure Supabase and Google secrets.
- Configure Vertex agent ID.
- Apply migrations.
- Start FastAPI and verify health endpoints.
- Run OAuth and voice smoke tests.

### Agent

- Configure Google Cloud project/location/bucket.
- Enable Vertex AI and required APIs.
- Package the ADK agent and dependencies.
- Deploy `AdkApp`.
- Store reasoning-engine resource ID.
- Verify per-user OAuth credential resolution.

### Supabase

- Create project and configure Auth providers.
- Configure redirect URLs and email templates.
- Apply backend and contact migrations.
- Deploy Edge Functions.
- Configure Resend API secret and site URL.
- Enforce RLS and restrict service-role key use.

### External services

- Configure Gmail and Calendar API scopes.
- Configure Google Cloud STT/TTS.
- Configure HeyGen API and avatar IDs.
- Configure domain ownership and OAuth consent screen.
- Verify Resend sender-domain configuration.

---

## 10. Recommended Component-Level Documentation

For maintainability, each major component should gain or retain the following documents:

- **Frontend:** route table, state model, MediaRecorder behavior, avatar lifecycle, and API contracts.
- **Backend:** OpenAPI-generated API docs plus dependency-injection diagram and authentication flow.
- **Agent:** tool catalog, prompt ownership, session-state catalog, and cross-agent workflow sequences.
- **Database:** canonical ERD, migration sequence, trigger inventory, and RLS matrix.
- **OAuth:** state format, token encryption, refresh policy, and disconnect behavior.
- **Supabase:** Edge Function catalog and environment secret inventory.
- **Deployment:** environment matrix, resource IDs, smoke test procedure, and rollback procedure.
- **Security:** threat model, PII handling, logging redaction, and incident response.

---

## 11. Overall Conclusion

Oprina is a substantial full-stack, multimodal AI application with clearly identifiable layers and practical integrations for conversational email and calendar management. Its strongest architectural characteristics are the separation of the frontend, FastAPI orchestration, repository data access, specialized ADK agents, and external service integrations. The system also demonstrates a complete user journey from authentication and voice capture through agent delegation and conversation persistence.

The highest-priority improvements before broad production reliance are:

1. align the avatar quota to one canonical value;
2. remove or isolate duplicated implementations;
3. harden authentication, OAuth state, secrets, and RLS;
4. replace or supplement process-local background tasks with distributed scheduling;
5. add end-to-end tests for voice, OAuth, account deletion, and avatar switching;
6. standardize response/event schemas across Vertex SDK versions;
7. pin dependencies and define a migration sequence;
8. audit logging and privacy retention; and
9. reconcile the README/documentation claims with the implementation.

With those items addressed, the project provides a strong foundation for a maintainable voice-first productivity assistant and for expansion into additional agents and services.

---

## Appendix A: Component-to-Path Reference

| Major component | Primary paths |
|---|---|
| Frontend application | `frontend/src/App.tsx`, `frontend/src/pages/`, `frontend/src/components/` |
| Frontend authentication | `frontend/src/context/AuthContext.tsx`, `frontend/src/supabaseClient.ts` |
| Frontend dashboard | `frontend/src/pages/DashboardPage.tsx` |
| Backend entry point | `backend/app/main.py` |
| Backend configuration | `backend/app/config.py` |
| API routes | `backend/app/api/endpoints/` |
| Dependency injection/auth | `backend/app/api/dependencies.py`, `backend/app/utils/supabase_auth.py` |
| Backend services | `backend/app/core/services/` |
| Database repositories | `backend/app/core/database/repositories/` |
| Speech integrations | `backend/app/core/integrations/speech/` |
| Vertex integration | `backend/app/core/integrations/client.py` |
| Backend migrations | `backend/migrations/` |
| Root agent | `oprina/agent.py`, `oprina/prompt.py` |
| Email agent | `oprina/sub_agents/email/` |
| Calendar agent | `oprina/sub_agents/calendar/` |
| Gmail tools | `oprina/tools/gmail.py` |
| Calendar tools | `oprina/tools/calendar.py` |
| Auth/tool utilities | `oprina/tools/auth_utils.py`, `oprina/common/` |
| Cross-agent workflows | `oprina/tools/workflows.py` |
| Local agent setup | `oprina/setup_gmail.py`, `oprina/setup_calendar.py` |
| Vertex deployment | `vertex-deployment/deploy.py` |
| Supabase migrations | `supabase/migrations/` |
| Supabase Edge Functions | `supabase/functions/` |
| Container definition | `Dockerfile` |
| Main project docs | `README.md`, `docs/` |
