# Oprina — Team Demo Flow (4 people)

Full demo script for a **4-person team presentation**, with **Harshitha’s UI/UX section** built in.

**Total target:** ~15–18 minutes + Q&A  
**Stack:** Local demo at `http://localhost:5173` (frontend) + `http://localhost:8000` (backend)

---

## Team roles (from Project Formation)

| Person | Role | Demo owns |
|--------|------|-----------|
| **Bharath** | Team lead, backend, Gmail/Calendar services | Intro, wrap-up, backend/API glue |
| **Harshitha** | **Frontend UI, avatar interface, voice controls** | **UI/UX live walkthrough** |
| **Krishna** | AI agents, Google API / OAuth integration | Multi-agent system, Gmail tools, evaluation |
| **Daniel** | Cloud deployment, database, security, Supabase | Infra, Supabase, RLS, Vertex deploy |

---

## Full demo timeline

```
[0:00]  Bharath     — Opening + what Oprina is (2 min)
[2:00]  Harshitha   — UI/UX: landing → dashboard → live use (4–5 min)  ← YOU
[7:00]  Krishna     — Under the hood: agents + integrations (3–4 min)
[11:00] Daniel      — Deployment, database, security (3 min)
[14:00] Bharath    — Closing + Q&A handoff (1–2 min)
```

Adjust if your advisor wants longer—**don’t let one person run past 5 min**.

---

## Before everyone goes live (shared checklist)

**One person (Daniel or Bharath) 10 min before:**

- [ ] Backend: `uvicorn app.main:app --reload --port 8000`
- [ ] Frontend: `npm run dev` → `:5173`
- [ ] Health: `http://localhost:8000/api/v1/health/ping` → `{"status":"ok"}`
- [ ] Logged into dashboard (Harshitha’s account or shared demo account)
- [ ] Avatar **Ready**, Gmail + Calendar **connected**
- [ ] Browser: one window, zoom 100%, extra tabs closed

**Harshitha before your section:**

- [ ] Dashboard already open (or Home at `/` if you start from landing)
- [ ] **+ New chat** ready—don’t demo inside a messy old thread unless showing history on purpose
- [ ] Text demo prompts copied (see bottom of this file)

---

## Segment 1 — Bharath (~2 min)

**Screen:** Optional slide or just talk, then hand to Harshitha.

**Say (example):**

> “Oprina is a voice-first AI assistant with a visual avatar for Gmail and Google Calendar—not a generic chatbot. Users speak or type; a multi-agent system on Vertex AI routes the request; the backend handles auth, voice, and OAuth; and the frontend is what you’ll see next. Harshitha built the UI—she’ll walk you through the actual product.”

**Handoff to Harshitha:**

> “Harshitha, show us what the user sees.”

---

## Segment 2 — Harshitha (~4–5 min) **YOUR SECTION**

**You own:** everything the **user sees and clicks**—layout, avatar, chat, sessions, settings screens.  
**You do NOT need to explain:** ADK routing, Supabase migrations, Cloud Run—teammates cover that.

### Team opener (Harshitha speaks, “we” voice)

> “We’ll walk through what the user sees—from the landing page to sending a real email—how we designed the UI so voice, avatar, and chat work together without feeling like a normal text-only assistant.”

---

### Step 1 — Landing page `/` (~45 sec)

**Navigate:** `http://localhost:5173/`

**Show & say:**

| Show | Say |
|------|-----|
| Hero avatar + headline | “First impression is avatar-forward—not a blank chat box.” |
| **Try Oprina** CTA | “Clear path to signup; marketing explains value before signup.” |
| Feature cards (mic, mail, zap) | “Voice, Gmail/Calendar integration, and AI assistance—visible upfront.” |
| How it works (3 steps) | “Connect Google → talk to Oprina → get work done. UI mirrors that story.” |

**Don’t:** Click through signup unless you have time—jump to dashboard if already logged in.

**Transition:**

> “After login, users land on the main workspace—the core of our frontend.”

**Go to:** `/dashboard`

---

### Step 2 — Dashboard layout (~90 sec)

**Walk the three panels—left → center → right.**

#### Left sidebar

| Show | Say |
|------|-----|
| **+ New chat** | “New session in one click—like modern chat apps, but for work tasks.” |
| Session history | “Titles come from what you did—‘Send an email…’—so users can return to context.” |
| **Connect Apps** | “Integrations are one click from the sidebar, not buried.” |
| Profile at bottom | “User identity stays visible.” |

**Action:** Click **+ New chat**.

#### Center — Avatar (your specialty)

| Show | Say |
|------|-----|
| Avatar + **Ready** | “Center panel is our differentiator—we built static and streaming avatar modes.” |
| **Switch to Streaming** (if it works) | “HeyGen streaming when available; static fallback if quota or network fails.” |
| Mic, volume, pause/stop | “Voice controls for real desk use—volume, mic, playback control.” |

**Say:**

> “Users aren’t only listening—they see a face. Voice controls sit next to the avatar so speak-and-see feels natural.”

#### Right — Conversation

| Show | Say |
|------|-----|
| Message thread | “Full transcript—every draft and confirmation is visible.” |
| Text input hint | “We encourage typing for emails, links, and exact names—even in a voice product.” |

---

### Step 3 — Live UX demo (~2 min)

**Use the text box** (reliable in a room; mention voice works the same).

| # | Type this | Say while it runs |
|---|-----------|-------------------|
| 1 | `List my recent emails` | “Natural language in; results in the conversation panel.” |
| 2 | `Draft an email to harshitha.vadapalli@sjsu.edu with subject Team Demo and body Hello from our CMPE 295A demo` | “Oprina shows the draft and asks before sending—that’s intentional UX for trust.” |
| 3 | `Yes, send it` | “User confirms in plain language; success shows in the same thread.” |

**If fast:** “Same flow works with the mic—Krishna’s agents handle the intent behind this UI.”

**Don’t explain Vertex or tool names**—that’s Krishna’s segment.

---

### Step 4 — Connected Apps (~45 sec)

**Go to:** Sidebar → **Connect Apps** (`/settings/connected-apps`)

| Show | Say |
|------|-----|
| Gmail connected | “Users see connection state before asking Oprina to act on mail.” |
| Calendar connected | “Same for calendar—no hidden integrations.” |

**Say:**

> “Krishna and Bharath wired OAuth on the backend; on the frontend we made connection status clear and easy to reach.”

**Don’t disconnect live.**

---

### Your closer + handoff to Krishna

> “So our UI story: landing page sets expectations → three-panel workspace with avatar, voice controls, and chat → visible confirm-before-send → connected apps in settings. We built this in React and TypeScript. Krishna will show what happens under the hood when we send that message.”

**Handoff:**

> “Krishna, over to you for the agent side.”

---

## Segment 3 — Krishna (~3–4 min)

**Screen:** Same dashboard or architecture slide + optional terminal.

**Owns:** Root agent → email/calendar agents, Gmail tools, OAuth flow technically, evaluation/baselines.

**Harshitha:** Stay quiet or nod; don’t re-demo the UI unless he asks you to click something.

**Typical handoff to Daniel:**

> “Daniel, how this is deployed and secured.”

---

## Segment 4 — Daniel (~3 min)

**Owns:** Supabase, RLS, Vertex Agent Engine deploy, env/reproducibility, security (encryption).

**Harshitha:** Optional one line if he shows Connected Apps screenshot—you built that screen.

**Handoff to Bharath for close.**

---

## Segment 5 — Bharath (~1–2 min)

**Wrap:** Semester progress, Workbook 2, next steps (295B), open Q&A.

---

## What each person should NOT cover (avoid overlap)

| Person | Skip this—someone else owns it |
|--------|--------------------------------|
| **Harshitha** | ADK agent code, PERT charts, RLS SQL, Vertex deploy commands |
| Krishna | Pixel-level UI layout, avatar CSS, sidebar design |
| Daniel | Live email demo in the chat (unless backup) |
| Bharath | Long UI tour (Harshitha already did it) |

---

## Harshitha — quick reference card

**Your files:** `frontend/src/pages/DashboardPage.tsx`, `Sidebar.tsx`, `StaticAvatar.tsx`, `HeyGenAvatar.tsx`, `ConversationDisplay.tsx`, `VoiceControls.tsx`

**Your stack line:**

> “React 18, TypeScript, Vite, Tailwind—dashboard shell, avatar components, conversation panel, and voice control bar.”

**Your 3 UX wins:**

1. Avatar + chat in one view—not voice-only  
2. Confirm-before-send visible in the thread  
3. Sessions + Connect Apps without leaving the workspace  

**Copy-paste prompts:**

```text
List my recent emails
```

```text
Draft an email to harshitha.vadapalli@sjsu.edu with subject Team Demo and body Hello from our CMPE 295A demo
```

```text
Yes, send it
```

---

## If something breaks during YOUR section

| Problem | Say & do |
|---------|----------|
| Slow agent | “Backend is calling Vertex—give it a few seconds.” |
| Mic fails | “We support text for precision—same UX path.” |
| Avatar not ready | “Static mode is our fallback—streaming is optional.” |
| Send fails | Open **old session** in sidebar that already shows “Email sent successfully.” |

---

## One slide for your part (if you need a title slide)

**Title:** Frontend & Avatar UI — User Experience Demo  
**Bullets:**

- Landing → Dashboard (sidebar | avatar | conversation)  
- Voice + text in one workspace  
- Confirm-before-send in the chat thread  
- Connected Apps + session history  

---

## Present-tense script — full speak + type flow

**Full cheat sheet with every click and message:** `docs/UI_Demo_Speak_And_Type.md`

Quick version below — use the cheat sheet on your phone during the demo.

---

### BEFORE (silent)

- Open `http://localhost:5173/dashboard`, avatar Ready, click **+ New chat**

### OPENER

> Thanks Bharath. We’re going to walk through what the user sees—from our landing page to sending a real email.

### LANDING — type in browser: `http://localhost:5173/`

Say landing + features + how it works → then go to dashboard.

### DASHBOARD — type: `http://localhost:5173/dashboard`

Walk left (click **+ New chat**) → center (avatar) → right (conversation).

### LIVE DEMO — type each line, click **Send**, wait for reply

**Message 1:**

```
List my recent emails
```

**Message 2:**

```
Draft an email to harshitha.vadapalli@sjsu.edu with subject Team Demo and body Hello from our CMPE 295A demo
```

**Message 3:**

```
Yes, send it
```

**Optional message 4:**

```
What's on my calendar this week?
```

### CONNECTED APPS — click **Connect Apps** or `http://localhost:5173/settings/connected-apps`

### CLOSE

> Our UI flow: landing → dashboard → confirm-before-send → connected apps. We built this in React and TypeScript. Krishna, over to you.

---

Good luck tomorrow—you’re presenting **our** product as a team; the UI section shows how **we** brought it together for the user.
