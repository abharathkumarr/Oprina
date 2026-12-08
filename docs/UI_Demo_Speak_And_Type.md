# Oprina UI Demo — Full Flow From Starting Page

**Who:** You (Harshitha) — second after Bharath  
**Time:** ~5 minutes  
**Voice:** say “we / our”

---

## BEFORE YOU START (do this silently)

1. Backend + frontend running (`:8000` and `:5173`)
2. Stay **logged in** as Harshitha
3. Connected Apps: Gmail ✅ Calendar ✅
4. If you see red error **“No agent session found”** → click **+ New chat** first
5. Keep this file open on your phone

---

## STEP 0 — OPENER (say)

> Thanks Bharath. We’ll walk through the UI from our starting page to a live email and calendar flow.

---

## STEP 1 — STARTING PAGE (Landing)

**Do:** In the address bar, go to:

```
http://localhost:5173/
```

**Point & say (in order):**

| # | What you point to | What you say |
|---|-------------------|--------------|
| 1 | Avatar on left | “This is our starting page. Users see the avatar first—not a blank chat box.” |
| 2 | Headline | “Oprina is a conversational AI avatar assistant for email and calendar.” |
| 3 | **Try Oprina** button | “Clear call to action—Try Oprina.” |
| 4 | Feature cards (scroll a bit) | “We highlight three things: natural voice control, Gmail and Calendar integration, and smart AI help.” |
| 5 | How it works (scroll) | “Three steps: connect Google, talk to Oprina, boost productivity.” |

**Say:**

> Now we’ll go into the product workspace—the dashboard.

**Do:** Go to:

```
http://localhost:5173/dashboard
```

---

## STEP 2 — DASHBOARD LAYOUT (show the 3 panels)

**Do:** Click **+ New chat** (left sidebar)

**Say:**

> This is the core UI we built—three panels.

### Left sidebar

| Point to | Say |
|----------|-----|
| **+ New chat** | “Users start a fresh session here.” |
| Recent conversations | “Past chats stay listed so they can jump back.” |
| **Connect Apps** | “Integrations are one click—not buried.” |
| Your name at bottom | “Profile shows who’s logged in.” |

### Center — Avatar

| Point to | Say |
|----------|-----|
| Avatar + green **Ready** | “Center is our avatar panel. Ready means it’s loaded.” |
| **Switch to Streaming** | “Static avatar by default; streaming with HeyGen when available.” |
| Mic / volume / pause / stop | “Voice controls for real desk use.” |

### Right — Conversation

| Point to | Say |
|----------|-----|
| Conversation header | “Right side is the chat transcript.” |
| Text box | “We support typing for emails, links, and exact names—even though we’re voice-first.” |

---

## STEP 3 — LIVE EMAIL DEMO

**Say:**

> We’ll run a live email flow in the text box.

### Message 1 — List emails

**Type:**

```
List my recent emails
```

**Click:** **Send** → wait for reply

**Say:**

> Natural language in—results show in our conversation panel.

### Message 2 — Draft email

**Type:**

```
Draft an email to harshitha.vadavalli@sjsu.edu with subject Team Demo and body Hello from our CMPE 295A demo
```

**Click:** **Send** → wait for draft + “Should I send?”

**Say:**

> Oprina shows the draft and asks before sending. We designed that confirm step so users don’t accidentally send.

### Message 3 — Confirm send

**Type:**

```
Yes, send it
```

**Click:** **Send** → wait for success

**Say:**

> We confirm in plain language—and success appears in the same thread.

---

## STEP 4 — LIVE CALENDAR DEMO

**Say:**

> Same UI for calendar—one conversation panel.

**Type:**

```
List my calendar events from August 5 to August 10, 2026
```

**Click:** **Send** → wait for the 3 events

**Say:**

> Oprina found our project events—architecture discussion, team demo rehearsal, and frontend UI walkthrough.

---

## STEP 5 — CONNECTED APPS

**Do:** Click **Connect Apps** (bottom of left sidebar)

*(or go to `http://localhost:5173/settings/connected-apps`)*

| Point to | Say |
|----------|-----|
| Gmail connected | “Users see Gmail is linked before asking Oprina to send mail.” |
| Calendar connected | “Same for Calendar. Krishna and Bharath wired OAuth; we made status clear on the frontend.” |

**Do NOT** click Disconnect.

---

## STEP 6 — CLOSE + HANDOFF (say)

> So our UI flow: starting page → three-panel dashboard → email with confirm-before-send → calendar in the same chat → connected apps. We built this in React and TypeScript.

> Krishna will show what happens under the hood.

> Krishna, over to you.

---

## COPY-PASTE BOX (only these 4 lines)

```
List my recent emails
```

```
Draft an email to harshitha.vadavalli@sjsu.edu with subject Team Demo and body Hello from our CMPE 295A demo
```

```
Yes, send it
```

```
List my calendar events from August 5 to August 10, 2026
```

---

## IF SOMETHING BREAKS

| Problem | Fix |
|---------|-----|
| Red error: No agent session found | Click **+ New chat**, then send again |
| Agent slow | “Our backend is calling Vertex—give it a few seconds.” |
| Email fails | Open an older chat that already shows “Email sent successfully.” |
| Calendar empty | Use only the Aug 5–10 date prompt above |
| Avatar not Ready | Stay on Static Avatar—don’t click streaming |

---

## ONE-LINE MAP

```
Landing (/) → Dashboard (3 panels) → Email (list → draft → yes) → Calendar (Aug 5–10) → Connect Apps → Krishna
```
