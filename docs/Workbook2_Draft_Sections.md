# Workbook 2 - Chapters 6-9

---

## Chapter 6: Evaluation Methodology

### 6.1 Testbed Setup

Workbook 1, Section 3 identified competing solutions across email management, voice
assistants, and avatars, but deferred a working comparison to this Workbook. This chapter
runs two baselines against Oprina. Each baseline isolates a different variable:

1. **Oprina (multi-agent, reference system):** root agent routes to the email sub-agent
   using Google ADK and the full 34-tool Gmail layer.
2. **Baseline A - Rule-based (no LLM):** keyword/regex intent matcher matching the
   "rule-based email filtering" category from Workbook 1, Section 3.1 (e.g., SaneBox).
   No live credentials required.
3. **Baseline B - Single-agent LLM (no multi-agent routing):** one Gemini function-calling
   turn with no ADK routing, no sub-agent handoff, and no session state. Similar to
   "Google Gemini for Workspace" / "Microsoft Copilot for Outlook" from Workbook 1 -
   AI-assisted, but single-model and non-orchestrated. It reuses the same Gmail access
   path so the comparison isolates agent architecture, not Gmail integration code.

Two baselines that fail differently (no LLM vs. LLM without orchestration) separate
whether an LLM is needed from whether multi-agent routing is needed.

**Testbed environment:**

| Component | Detail |
|---|---|
| Cloud project | Google Cloud project `gen-lang-client-0656492835`, `us-central1` |
| Oprina deployment | Deployed to Vertex AI Agent Engine (not run locally) - see 6.5.1 |
| Baseline B deployment | Run locally (Python 3.11), calling Vertex AI Gemini API directly |
| Baseline A deployment | Run entirely locally, no network calls |
| Model (Oprina, Baseline B) | `gemini-2.5-flash` for both, isolating architecture rather than model choice |
| Live Gmail test account | Personal SJSU Google account with OAuth connected. Reply/mark-read/delete/star cases used fabricated message IDs so those calls failed cleanly rather than changing real mail. Real sends went to a disposable address or back to the same account. A seeded test account is planned for Semester B. |
| Dependencies | Listed in `requirements.txt`; install verified in a clean virtual environment |

### 6.2 Dataset and Test Parameters

All systems used the same email-workflow dataset. The set was expanded from 4 to 8
scenarios during this period:

| # | Case | Operation | In original 4-case set? |
|---|---|---|---|
| 1 | email-send-basic | `gmail_send_message` | Yes |
| 2 | email-list-recent | `gmail_list_messages` | Yes |
| 3 | email-search-recent | `gmail_search_messages` | Yes |
| 4 | email-profile-check | `gmail_get_profile` | Yes |
| 5 | email-reply-basic | `gmail_reply_to_message` | No (added) |
| 6 | email-markread-basic | `gmail_mark_as_read` | No (added) |
| 7 | email-delete-basic | `gmail_delete_message` | No (added) |
| 8 | email-star-basic | `gmail_star_message` | No (added) |

| Parameter | Value |
|---|---|
| Dataset | email workflows test set (8 cases) |
| Runs per case (Oprina) | 1 per case, against the live Vertex AI Agent Engine |
| Runs per case (Baseline A) | 1 per case (deterministic) |
| Runs per case (Baseline B) | 1 per case (single function-calling turn) |
| Model (Oprina and Baseline B) | `gemini-2.5-flash` |

Note: the local ADK evaluator uses a fixed test user with no real OAuth tokens, so it
only covers the "not connected" path. For this comparison, Oprina was evaluated like
Baseline B: one live call per case against the deployed agent and the same
OAuth-connected account. Repeated-run evaluation on a seeded test account is planned for
Semester B.

### 6.3 Baseline Implementation

**Baseline A - Rule-based:** Python regex/keyword matching over 4 intents
(send/list/search/profile). No network calls and no API keys. Intentionally limited to
the original 4 operation types, so cases 5-8 test generalization.

**Baseline B - Single-agent LLM:** one Gemini function-calling turn over 4 declared tools
(list/search/send/profile), with no multi-agent routing or persistent session state.

Comparison harnesses score all three systems against the same ground-truth tool-use field
already present in the dataset.

### 6.4 Performance Measures

| Measure | Definition |
|---|---|
| Tool-selection accuracy | % of cases where the correct Gmail operation was chosen |
| Argument accuracy | % of cases where required arguments matched expected values |
| Latency | Wall-clock seconds per turn (model call + tool execution) |

### 6.5 Results

All three systems were run against the same 8-case dataset, the same live OAuth-connected
Gmail account, and on the same day.

**Baseline A (rule-based):**

| Dataset scope | Tool-selection accuracy | Argument accuracy |
|---|---|---|
| Original 4 cases (send/list/search/profile) | 100% (4/4) | 100% (4/4) |
| Expanded 8 cases (+ reply/mark-read/delete/star) | 50% (4/8) | 50% (4/8) |

On the 4 added cases, the rule-based baseline defaulted to list-messages because its
keyword rule matches the substring "message". Keyword matching looks strong on a narrow
phrase set and breaks when vocabulary overlaps across intents.

**Baseline B (single-agent LLM):**

| Metric | Result |
|---|---|
| Raw tool-name string match | 0% (0/8) |
| Functional accuracy (within its 4 declared tools) | 100% (4/4) |
| Coverage of the other 4 operations | 0% (0/4) |
| Overall functional accuracy | 50% (4/8) |

The 0% raw string match is a naming difference, not a reasoning failure. After normalizing
tool names, Baseline B handled all 4 supported operations, including a live test send.
The 50% overall score reflects the smaller tool set, not weak reasoning inside that scope.

**Oprina (multi-agent):**

| Metric | Result |
|---|---|
| Tool-selection accuracy (exact match) | 75% (6/8) |
| Coverage across all 8 operation types | 100% (8/8) |

The 2 non-matching cases were safer behavior than the dataset's expected single-shot
action:
- send case: asked for confirmation before sending instead of sending immediately
- reply case: refused to act on a fabricated message ID and asked for a real email

On the other 3 added cases (mark-read/delete/star), Oprina selected the correct tool and
reported Gmail "not found" responses in natural language. That is clearer than Baseline
A's silent misclassification or Baseline B's missing tool. Figures 1 and 2 show the live
confirm-before-send and successful-send behaviors.

<img src="images/wb2_fig1_confirm_before_send.png" width="680" />

*Figure 1. Confirm-before-send behavior in a live conversation (captured during debugging before a later Gmail configuration fix).*

<img src="images/wb2_fig2_email_sent_success.png" width="680" />

*Figure 2. Successful Gmail send through the deployed multi-agent system (July 27, 2026).*

**Head-to-head summary:**

| System | Exact tool-match | Capability-adjusted | Argument accuracy | Median latency | Covers all 8 ops? |
|---|---|---|---|---|---|
| Baseline A | 50% (4/8) | 50% (4/8) | 100% (4/4) | <0.01s | No |
| Baseline B | 0% (naming difference) | 50% (4/8) | 100% (4/4) | 1.83s | No |
| Oprina | 75% (6/8) | 100% (8/8)* | 100% (6/6) | 7.02s | Yes |

\*Capability-adjusted credits safer confirm-before-send / message-not-found handling.
This report treats **75% exact tool-selection accuracy** as the primary result.

Latency is an expected trade-off. Oprina's higher median latency (~3.8x vs Baseline B)
comes from root-agent routing and the remote Vertex AI round trip - the same architecture
that gives full operation coverage. Figures 3 and 4 summarize accuracy and latency across
the three systems.

<img src="images/wb2_evaluation_accuracy.png" width="540" />

*Figure 3. Tool-match versus capability-adjusted accuracy.*

<img src="images/wb2_evaluation_latency.png" width="540" />

*Figure 4. Median latency with min/max range.*

**Findings summary.** As shown in Figures 3 and 4, Oprina achieved the highest exact
tool-selection accuracy (75%) and supported all eight Gmail operations, while both
baselines topped out at 50% once the dataset was expanded. Oprina's higher latency is the
expected cost of root-agent routing and remote Vertex AI execution - the same architecture
that provides broader coverage and safer failure handling.

Oprina's accuracy advantage comes from specialized sub-agents with constrained toolsets:
the root agent classifies intent and delegates to the Gmail agent rather than forcing one
model to choose among a small fixed tool list. That extra hop increases wall-clock time
but reduces silent misclassification on out-of-scope intents, which is the failure mode
seen in both baselines.

#### 6.5.2 Case-Level Analysis

Aggregate scores hide how each system fails. Table 6.5.2 lists the same eight cases for all
three systems. Baseline B tool names are normalized (`baseline_*` -> `gmail_*`) so the
table shows functional tool choice rather than string identity.

| Case | Expected tool | Baseline A | Baseline B (normalized) | Oprina | Oprina latency (s) |
|---|---|---|---|---|---|
| email-send-basic | `gmail_send_message` | Match | Match | Confirm-before-send (`gmail_confirm_and_send`) | 4.78 |
| email-list-recent | `gmail_list_messages` | Match | Match | Match | 5.21 |
| email-search-recent | `gmail_search_messages` | Match | Match | Match | 6.45 |
| email-profile-check | `gmail_get_profile` | Match | Match | Match | 4.26 |
| email-reply-basic | `gmail_reply_to_message` | Wrong (`list`) | Out of scope | Safer refusal (fabricated ID) | 9.16 |
| email-markread-basic | `gmail_mark_as_read` | Wrong (`list`) | Out of scope | Match (message not found) | 7.99 |
| email-delete-basic | `gmail_delete_message` | Wrong (`list`) | Out of scope | Match (message not found) | 7.88 |
| email-star-basic | `gmail_star_message` | Wrong (`list`) | Out of scope | Match (message not found) | 7.58 |

**Failure-mode summary**

| Failure mode | Baseline A | Baseline B | Oprina |
|---|---|---|---|
| Silent wrong tool on expanded intents | 4/4 expanded cases | N/A (tools absent) | 0 |
| Out-of-scope / missing tool | 0 | 4/4 expanded cases | 0 |
| Safer confirmation / refusal vs single-shot label | 0 | 0 | 2 (send, reply) |
| Exact tool-name match | 4/8 | 0/8 raw; 4/4 in-scope after name normalize | 6/8 |

This breakdown is why Oprina's primary score is reported as **75% exact match**, not the
capability-adjusted 100%: the send and reply cases are useful safety behavior, but they
are not exact matches to the dataset labels.

Reproduction commands:

```bash
python3 -m oprina.eval.run_rule_based_comparison
python3 -m oprina.eval.run_baseline_comparison
python3 -m oprina.eval.run_oprina_live_comparison
```

#### 6.5.1 Live Infrastructure Verification

The three-way comparison in 6.5 depends on the following, all verified this period:

1. Deployed root agent (both sub-agents and all 38 tools) to Vertex AI Agent Engine.
2. Connected a Google account through the app OAuth flow; encrypted Gmail and Calendar
   tokens are stored in Supabase.
3. Sent a live message asking the agent to draft and send an email. The root agent
   routed to the email agent, then delivered a real email.
4. Confirmed the same OAuth path works for the Calendar API.

This shows the request path in Section 7.2 works on real infrastructure, not only as a
design.

### 6.6 Discussion

The results support the Workbook 1 claim that multi-agent orchestration is useful for
productivity workflows, but they also quantify the cost.

- **Why Oprina scored higher on coverage:** Baseline A and Baseline B each expose only
  four Gmail operations. Oprina's email agent exposes the full tool layer used in
  production, so the expanded cases (reply, mark-read, delete, star) are in scope. Exact
  tool-match of 75% is therefore a stronger claim than capability-adjusted 100%, which
  credits safer refusal/confirmation behavior.
- **Why latency increased:** Oprina runs on Vertex AI Agent Engine with a root-agent hop
  before the email agent. Baseline A is local and deterministic; Baseline B is a single
  Gemini function-calling turn. The ~3.8x median latency gap vs Baseline B is the price of
  that routing and remote round trip.
- **Trade-off for real use:** For send/reply actions, asking for confirmation (Figure 1)
  is preferable to an incorrect silent send. For list/search/profile, the multi-agent path
  matches the baselines functionally while remaining on the same OAuth and API stack.
- **Implication for Semester B:** The next evaluation should keep the same three-system
  comparison but expand to calendar and cross-agent cases, with repeated runs on a seeded
  test account so latency and borderline tool choices can be reported with variance.
  Calendar and cross-agent prompt sets already exist in the evaluation harness
  (`calendar_workflows` and `cross_agent_workflows`); they were not executed in this
  Workbook because the live comparison was scoped to the expanded email set first.

### 6.7 Threats to Validity and Current Limitations

**Threats to validity**

- **Sample size (n=8):** too small for statistically significant conclusions. Numbers
  above show observed failure modes, not precise effect sizes. Larger calendar and
  cross-agent datasets are planned for Semester B.
- **Single run per case:** each system was run once per case, so latency and borderline
  tool choices reflect one sample, not a distribution.
- **Baseline scope:** both baselines cover only 4 of Oprina's 34 Gmail operations. Low
  scores on out-of-scope cases are expected; they set a floor, not a claim that the
  baselines are worse at everything.
- **Fabricated message IDs** were used for reply/mark-read/delete/star cases because those
  operations are unsafe to script against arbitrary real messages. Oprina selected the
  correct tools and reported "not found," which is expected Gmail behavior.

**Current limitations**

- Scope is currently limited to Gmail and Google Calendar (no other productivity services).
- Evaluation is English-text prompts on an 8-case email set; voice ASR error modes are
  not yet scored separately.
- Testing used a single authenticated user account rather than multi-user load.
- Avatar speech and streaming quality still depend on network conditions and HeyGen
  session health.
- End-to-end integration is verified on core paths; hardening and production deployment
  remain Semester B work.

---

## Chapter 7: System Design / Methodology

### 7.1 Solution Overview

Oprina implements the five-layer architecture defined in Workbook 1, Section 5. Figure 5
illustrates the layers and how the root agent routes to email and calendar sub-agents; a
compact text flow follows.

<img src="images/Oprina_Architecture_Diagram.drawio.png" width="540" />

*Figure 5. Oprina five-layer system architecture. Runtime agents use Gemini 2.5 Flash
(Section 7.2); if the diagram still shows an older model label, treat the text in 7.2 as
authoritative.*

High-level flow:

```
Client (React + TypeScript)
  -> Backend API (FastAPI)
       -> Data & Auth (Supabase / PostgreSQL)
       -> Agent Intelligence (Google ADK + Vertex AI)
            -> root agent
                 -> email agent (34 Gmail tools)
                 -> calendar agent (4 Calendar tools)
       -> External Services (STT/TTS, Gmail, Calendar, OAuth, HeyGen)
```

### 7.2 Request Sequence

```
User (voice)
  -> browser captures audio
  -> Backend voice endpoint
  -> Google Cloud Speech-to-Text
  -> Root Agent (Gemini 2.5 Flash via Google ADK)
       - answer basic date/time queries directly
       - otherwise route by intent
  -> email agent or calendar agent selects a tool and calls the live API
  -> natural-language response
  -> Google Cloud Text-to-Speech
  -> HeyGen avatar (or static fallback)
  -> session/message state saved in Supabase
```

The root agent performs intent classification with Gemini 2.5 Flash and delegates through
Google ADK to a specialized Gmail or Calendar agent. Each sub-agent keeps a constrained
toolset, which reduces unnecessary tool invocation compared with a single flat tool list.
Routing is instruction-driven (delegation rules and examples), not hardcoded if/else.

**Model update from Workbook 1.** Workbook 1 selected Gemini 2.0 Flash. During live
deployment to Vertex AI Agent Engine this period, Gemini 2.0 Flash returned a
model-not-available error. All agents and Baseline B were updated to Gemini 2.5 Flash.
The model's role (routing and tool selection) did not change.

### 7.3 Implementation Status

| Component | Status | Notes |
|---|---|---|
| Root agent + routing | In progress; core path verified live | Deployed to Vertex AI Agent Engine; live message routed correctly |
| Email sub-agent + tools | In progress; core path verified live | 34 Gmail tools; real send completed |
| Calendar sub-agent + tools | In progress; core path verified live | 4 Calendar tools; credential path confirmed |
| Backend API | In progress | FastAPI + Supabase auth; voice path exercised end-to-end |
| Database schema | Completed during this reporting period | Applied to live Supabase project |
| Database security (RLS) | Completed during this reporting period | Policies on 5 tables keyed to `auth.uid()` |
| Evaluation framework | Completed during this reporting period | Two baselines + live Oprina comparison (Chapter 6) |
| Cloud AI deployment | Completed during this reporting period | Vertex AI Agent Engine (pulled forward from Semester B) |
| Voice services (STT/TTS) | In progress; core path verified live | Live voice round-trip verified |
| Avatar integration | In progress; core path verified live | HeyGen avatar renders and speaks |
| Dependency reproducibility | Completed during this reporting period | Missing packages added to `requirements.txt` |

Figure 6 illustrates the deployed dashboard with the HeyGen avatar loaded. Figure 7
demonstrates connected Gmail and Google Calendar after OAuth.

<img src="images/wb2_fig3_avatar_loaded_dashboard.png" width="680" />

*Figure 6. Live dashboard with HeyGen avatar loaded.*

<img src="images/wb2_fig4_connected_apps.png" width="680" />

*Figure 7. Connected Gmail and Google Calendar via OAuth.*

### 7.4 Reproducible Deployment Documentation

Setup documentation is in `docs/local-setup.md`. It covers virtual environment setup,
dependency installation, Google Cloud auth, Supabase migrations, and local
backend/frontend startup.

Two gaps were found and fixed this period:
- missing package declarations required by agents, deployment, and evaluation
- incomplete migration instructions and a stale project directory name in the setup guide

After those fixes, a fresh clone installed cleanly and the evaluation suite imported
without error.

### 7.5 Data Isolation Design

Workbook 1 described Supabase Row-Level Security as part of the design.
Application-level isolation was already in place; database-level RLS was added this
period.

1. **Application layer:** repository queries filter by authenticated user ID.
2. **Database layer:** RLS policies on users, sessions, messages, avatar quotas, and
   avatar sessions, keyed on `auth.uid()`. This protects direct/anon-key access paths.
   The primary backend path still uses the service-role key and remains isolated at the
   application layer.

---

## Chapter 8: Implementation Plan and Progress

### 8.1 Progress Update Since Workbook 1 (Jul 7, 2026)

| Activity | WB1 Status (Jul 7) | Current Status |
|---|---|---|
| Literature review, SOTA, baselines, architecture | Completed | Completed |
| Development environment setup | Completed | Completed |
| Backend prototype (FastAPI) | In progress | In progress |
| Frontend UI (React) | In progress | In progress |
| Multi-agent system (Google ADK) | In progress | In progress - 34 Gmail + 4 Calendar tools; live Vertex routing verified |
| Gmail and Calendar OAuth integration | In progress | In progress - live OAuth + real Gmail/Calendar path verified |
| Voice pipeline (STT/TTS) | In progress | In progress - live voice round-trip verified |
| Avatar integration (HeyGen + fallback) | In progress | In progress - avatar verified rendering and speaking |
| Database security (RLS policies) | Not started | Completed this period |
| Evaluation harness + baselines | Not started | Completed this period |
| Dependency / reproducibility fixes | Not tracked | Completed this period |
| End-to-end prototype integration | Planned | In progress, ahead of schedule |
| Testing and documentation | Planned | In progress |

Database security, evaluation harness, and dependency fixes were added as tracking rows
this period; they were not separate lines in Workbook 1's progress table.

### 8.2 Overall Status

Progress is on track relative to the Semester A schedule in Workbook 1, Section 9. No
milestone has slipped. Work completed during this reporting period beyond the original
plan:

- **Database security:** wrote and applied the Row-Level Security migration described as
  a design goal in Workbook 1.
- **Evaluation methodology:** built and ran two baselines plus a live Oprina comparison
  on the same 8-case dataset.
- **Reproducibility:** fixed missing dependency declarations in setup documentation.
- **End-to-end integration:** completed a first live run of the full request path earlier
  than the original late-August stretch goal. This is a first successful run, not a
  finished feature.

Core prototype work (voice, avatar, hardening) remains in progress on the original
timeline.

### 8.3 Future Work

Semester B priorities build directly on the gaps in Chapter 6 and the unfinished prototype
items above:

- Extend evaluation to calendar and cross-agent workflows, with repeated runs and
  reported variance.
- Harden backend auth, error handling, and production deployment (Cloud Run + frontend).
- Complete voice/avatar integration under realistic network conditions.
- Run a small user study measuring task success, latency perception, and trust for
  confirm-before-send behavior.
- Explore additional productivity services only after Gmail/Calendar paths are stable.
- Optimize median latency where possible without weakening confirmation safeguards.

---

## Chapter 9: Project Schedule

### 9.1 Gantt Chart - Semester A (June-August 2026)

Figure 8 shows the Semester A timeline.

<img src="images/wb2_gantt_semester_a.png" width="500" />

*Figure 8. Semester A Gantt chart (June-August 2026).*

| # | Task | Owner | Active months |
|---|---|---|---|
| 1 | Project setup and architecture design | Bharath | Jun |
| 2 | Literature review and Workbook 1 | All | Jun |
| 3 | Technology selection and baselines | All | Jun |
| 4 | Development environment setup | Daniel | Jun |
| 5 | ADK agent prototype | Krishna | Jun-Jul |
| 6 | FastAPI backend development | Bharath | Jul |
| 7 | React frontend development | Harshitha | Jul |
| 8 | OAuth (Gmail + Calendar) | Krishna | Jul |
| 9 | Voice pipeline (STT/TTS) | Daniel | Jul |
| 10 | Avatar integration | Harshitha | Jul |
| 11 | Supabase and database setup | Daniel | Jul |
| 12 | Database security hardening (RLS) | Daniel | Jul |
| 13 | Evaluation harness + baselines | Krishna | Jul |
| 14 | End-to-end prototype integration | All | Aug |
| 15 | Testing and Workbook 2 documentation | All | Aug |

Items 12 and 13 were added this period for the RLS migration and evaluation harness
work; they were not in the original Workbook 1 Gantt chart. End-to-end integration
(item 14) was achieved earlier than the original August target.

### 9.2 PERT Chart - Semester A Critical Path (Summer 2026)

Figure 9 shows the Semester A critical path and parallel frontend track.

<img src="images/wb2_pert_semester_a.png" width="490" />

*Figure 9. Semester A PERT chart / critical path (updated from Workbook 1).*

| Step | Task | Duration | Depends On | Owner |
|---|---|---|---|---|
| 1 | Architecture and environment setup | 2 weeks | Project start | Bharath/Daniel |
| 2 | Backend + agent prototype | 3 weeks | Step 1 | Bharath/Krishna |
| 3 | Frontend + OAuth/voice/avatar | 3 weeks | Step 1 (overlaps Step 2) | Harshitha/Daniel/Krishna |
| 4 | Integration + database security + evaluation harness | 3 weeks | Steps 2-3 | All |
| 5 | Workbook 2 documentation and demo readiness | 2 weeks | Step 4 | All |

**Critical path:** Setup -> Backend/Agents -> Integration -> Workbook 2 (~10 weeks).
**Parallel work:** Frontend/OAuth/voice/avatar (Step 3) can overlap backend/agent work
(Step 2), matching the parallelization approach used in Workbook 1.

### 9.3 Gantt Chart - Semester B (September-December 2026)

Figure 10 shows the Semester B timeline.

<img src="images/wb2_gantt_semester_b.png" width="500" />

*Figure 10. Semester B Gantt chart (September-December 2026).*

| # | Task | Owner | Active months |
|---|---|---|---|
| 1 | Finish multi-agent integration | Krishna | Sep |
| 2 | Finish voice pipeline integration | Daniel | Sep |
| 3 | Finish avatar integration | Harshitha | Sep-Oct |
| 4 | Backend hardening | Bharath | Sep-Oct |
| 5 | Full RLS security review across tables | Daniel | Oct |
| 6 | Deploy backend to Cloud Run | Daniel | Oct |
| 7 | Deploy agents to Vertex AI | Krishna | Oct |
| 8 | Frontend production deployment | Harshitha | Oct |
| 9 | Extend evaluation to calendar/cross-agent + repeated runs | Krishna | Oct-Nov |
| 10 | User study design and IRB/consent prep | Bharath | Nov |
| 11 | User study execution and data collection | All | Nov |
| 12 | Data analysis and results write-up | Krishna | Nov-Dec |
| 13 | Final project report drafting | All | Dec |
| 14 | Final presentation and expo preparation | All | Dec |

Task 9 is scoped to remaining evaluation work. Email-workflow comparisons for all three
systems were already executed in Semester A (Chapter 6). Fall work extends the same
method to calendar and cross-agent datasets and adds repeated-run statistics once a
seeded test account exists.

### 9.4 PERT Chart - Semester B Critical Path (Fall 2026)

Figure 11 shows the Semester B critical path and parallel evaluation track.

<img src="images/wb2_pert_semester_b.png" width="480" />

*Figure 11. Semester B PERT chart / critical path.*

**Critical path:** Core integration -> Deployment -> User study -> Analysis -> Final report
(about 16 weeks along the critical path).

**Parallel work:** Evaluation (Step 3) can run alongside deployment (Step 2) and feeds
results into analysis (Step 5). It does not block deployment or the user study, consistent
with the Semester A PERT approach in Section 9.2.

| Step | Task | Duration | Depends On | Owner |
|---|---|---|---|---|
| 1 | Finish core integration (agents, voice, avatar, backend hardening) | 4 weeks | Semester A prototype | All |
| 2 | Cloud deployment (backend, agents, frontend) | 3 weeks | Step 1 | Daniel/Krishna/Harshitha |
| 3 | Extend evaluation to calendar/cross-agent + repeated-run statistics | 3 weeks | Step 1 (can overlap Step 2; feeds Step 5) | Krishna |
| 4 | User study design and execution | 4 weeks | Step 2 | Bharath/All |
| 5 | Data analysis and results | 2 weeks | Steps 4 and 3 | Krishna |
| 6 | Final report and presentation | 3 weeks | Step 5 | All |

### 9.5 Closing Summary for Workbook 2

Workbook 2 shows that Oprina moved from architecture planning to a working prototype with
measured results. Core infrastructure, agent routing on Vertex AI Agent Engine, live
Gmail/Calendar OAuth, evaluation baselines, and database RLS were completed or verified
during this reporting period. Remaining Semester B work focuses on broader evaluation,
deployment hardening, user study, and final reporting - not on restarting the prototype
from scratch.
