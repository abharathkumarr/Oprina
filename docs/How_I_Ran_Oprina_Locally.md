# How I Ran Oprina Locally

This is a practical walkthrough of what I set up and verified to run Oprina end-to-end. You can follow the same steps.

For full detail and troubleshooting, see `docs/local-setup.md`.

---

## What you need

- Python 3.11+
- Node.js 18+
- Google Cloud account
- Supabase project
- HeyGen API key (for avatar; optional if you use static fallback)
- Repo clone of Oprina

---

## Integrations I enabled


| Integration                                | Purpose                                               |
| ------------------------------------------ | ----------------------------------------------------- |
| **Google Cloud / Vertex AI**               | Gemini agents via Google ADK                          |
| **Gmail API**                              | Read / search / send email                            |
| **Google Calendar API**                    | Calendar tools                                        |
| **Google OAuth**                           | Connect Gmail + Calendar in the app                   |
| **Google Speech-to-Text / Text-to-Speech** | Voice input and spoken replies                        |
| **Supabase**                               | Auth, sessions, messages, encrypted OAuth tokens      |
| **HeyGen**                                 | Streaming avatar on the dashboard                     |
| **Vertex AI Agent Engine**                 | Deployed multi-agent system (root → email / calendar) |


**GCP APIs to enable in Google Cloud Console:**

- Vertex AI API
- Gmail API
- Google Calendar API
- Cloud Storage API
- IAM Service Account Credentials API
- Cloud Speech-to-Text API
- Cloud Text-to-Speech API

**OAuth scopes used (consent screen):**

- `gmail.readonly`, `gmail.send`, `gmail.modify`, `gmail.compose`
- `calendar`, `calendar.events`, `calendar.readonly`

---



## Manual vs automated

A lot of setup is **manual** (you click in a browser / console). Only some parts are scripts/CLI.

### Done manually (you have to do these yourself)


| Step                            | Where                                                         | What you do                                                                                                          |
| ------------------------------- | ------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| **Enable billing**              | Google Cloud Console                                          | Link a billing account to the GCP project (Vertex, Speech, etc. need this)                                           |
| **Create / select GCP project** | Google Cloud Console                                          | Pick project ID used in `.env`                                                                                       |
| **Enable APIs**                 | APIs & Services → Library                                     | Vertex AI, Gmail, Calendar, Cloud Storage, IAM Credentials, Speech-to-Text, Text-to-Speech                           |
| **OAuth consent screen**        | APIs & Services → OAuth consent                               | App name, scopes, add test users                                                                                     |
| **Create OAuth client**         | Credentials                                                   | Desktop and/or Web client; download client ID/secret; set redirect URI `http://localhost:8000/api/v1/oauth/callback` |
| **Browser Google login**        | Browser during `gcloud auth` / OAuth scripts / in-app Connect | Sign in and grant Gmail + Calendar access                                                                            |
| **Create Supabase project**     | supabase.com                                                  | New project; copy URL + **legacy JWT** anon/service keys                                                             |
| **Run SQL migrations**          | Supabase → SQL Editor                                         | Paste/run migration files (or `_combined_local_run_once.sql`)                                                        |
| **HeyGen account + API key**    | HeyGen dashboard                                              | Create key; put in `backend/.env` and `frontend/.env`                                                                |
| **Fill** `.env` **files**       | Editor                                                        | Paste project IDs, keys, agent ID, encryption key by hand                                                            |
| **Connect apps in UI**          | `http://localhost:5173` → Connected Apps                      | Click Connect Gmail / Calendar and approve in Google                                                                 |
| **Vertex / billing checks**     | GCP Console if deploy fails                                   | Confirm billing active, Vertex AI API enabled, quotas OK                                                             |




### Mostly automated (CLI / scripts, after the manual pieces above)


| Step                        | Command / action                                                                         |
| --------------------------- | ---------------------------------------------------------------------------------------- |
| Install Python deps         | `pip install -r requirements.txt`                                                        |
| Google Cloud CLI login      | `gcloud auth login` + `gcloud auth application-default login` (still opens browser once) |
| Local Gmail/Calendar tokens | `python setup_gmail.py` / `python setup_calendar.py` (opens browser)                     |
| Deploy agents to Vertex     | `python -m vertex-deployment.deploy`                                                     |
| Start backend               | `uvicorn app.main:app --reload --port 8000`                                              |
| Start frontend              | `npm install` + `npm run dev`                                                            |


---



## Step-by-step



### 1. Clone and Python environment

```bash
cd Oprina
python -m venv venv
source venv/bin/activate   # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
```

Keep the venv active for all Python commands below.

### 2. Google Cloud login

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud auth application-default login
```



### 3. OAuth credentials (local agent testing)

1. Google Cloud Console → APIs & Services → Credentials
2. Create OAuth client (Desktop app)
3. Configure OAuth consent screen + scopes above + add yourself as a test user
4. Download `credentials.json` into `oprina/`

```bash
cd oprina
python setup_gmail.py      # browser OAuth → gmail_token.pickle
python setup_calendar.py   # browser OAuth → calendar_token.pickle
ls -la *.pickle
```



### 4. Environment files

Copy templates and fill in real values:

```bash
# from project root
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

**Minimum values to set:**


| File            | Key items                                                                                                                                                                                                                                                  |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Root `.env`     | `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION=us-central1`, `GOOGLE_GENAI_USE_VERTEXAI=1`                                                                                                                                                                 |
| `backend/.env`  | Supabase URL + **legacy JWT** anon/service keys, OAuth client ID/secret, `ENCRYPTION_KEY`, `VERTEX_AI_AGENT_ID`, GCP project/location, HeyGen key, `FRONTEND_URL=http://localhost:5173`, `GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/oauth/callback` |
| `frontend/.env` | `VITE_BACKEND_URL=http://localhost:8000`, same Supabase URL + anon key, HeyGen key/avatar settings                                                                                                                                                         |


**Important Supabase note:** use the older JWT-style keys (`eyJ...`), not the newer `sb_publishable_` / `sb_secret_` keys. Auth admin calls fail with the new keys.

Generate encryption key if needed:

```bash
python -c "import base64, os; print(base64.b64encode(os.urandom(32)).decode())"
```



### 5. Supabase database migrations

In Supabase → SQL Editor, run in order (or paste `backend/migrations/_combined_local_run_once.sql` once):

1. `01_extensions.sql`
2. `02_users_table.sql`
3. `03_sessions_table.sql`
4. `04_messages_table.sql`
5. `05_oauth_columns.sql`
6. `06_avatar_qouta_table.sql`
7. `07_avatar_sessions_table.sql`
8. `08_row_level_security.sql`
9. `supabase/migrations/20240101_create_contact_tables.sql` (if using contacts)



### 6. Deploy agents to Vertex AI

From project root (venv active, root `.env` filled):

```bash
python -m vertex-deployment.deploy
```

Copy the returned **Agent Engine ID** into `backend/.env` as `VERTEX_AI_AGENT_ID`.

Model used in our run: `gemini-2.5-flash` (Gemini 2.0 Flash was not available on Vertex for this project).

### 7. Start backend

```bash
source venv/bin/activate
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Check: `http://localhost:8000/api/v1/health/ping`

### 8. Start frontend

```bash
cd frontend
npm install
npm run dev
```

Open: `http://localhost:5173`

### 9. Use the app

1. Sign up / log in (Supabase auth)
2. Connect **Gmail** and **Google Calendar** from Connected Apps (in-app OAuth)
3. Load the dashboard — HeyGen avatar should appear (or static fallback)
4. Try text or voice:
  - “Check my recent emails”
  - “What’s on my calendar?”
  - “Send an email to …” (confirm-before-send, then confirm)

---



## What I verified live

- Frontend + backend running together
- Gmail + Calendar OAuth connected in the UI
- Multi-agent routing on Vertex (root → email / calendar)
- Real Gmail send through the deployed agent path
- Voice STT → agent → TTS path
- HeyGen avatar rendering and speaking
- Supabase sessions/messages + RLS migration applied
- Evaluation baselines run against the same OAuth-connected Gmail account

---



## Quick daily restart (after first-time setup)

```bash
# Terminal 1
source venv/bin/activate
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2
cd frontend
npm run dev
```

Open `http://localhost:5173` and use the already-connected Gmail/Calendar account.

---



## Common gotchas

1. Venv not activated → import / ADK failures
2. Missing Application Default Credentials → Vertex / Speech fail
3. Wrong Supabase key type (`sb_*` instead of JWT) → auth 403
4. OAuth redirect URI mismatch → connect Gmail/Calendar fails
5. Empty `VERTEX_AI_AGENT_ID` → chat/agent calls fail
6. Consent screen test user not added → OAuth blocked in testing mode

---



## Repo pointers

- Full setup: `docs/local-setup.md`
- Architecture: `docs/architecture.md`
- Agents: `oprina/`
- Backend: `backend/`
- Frontend: `frontend/`
- Deploy: `vertex-deployment/`

