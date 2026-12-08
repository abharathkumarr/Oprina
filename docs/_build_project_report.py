"""
Builds the CMPE 295B final project report deliverable for Oprina, using the
chapter structure from the team's own previous (295A) final-report draft
(Introduction / Related Work / Problem Statement and System Architecture /
Methods and System Design / Evaluation Methodology and Materials / Results /
Discussion / Conclusion) with a detailed section/subsection outline
underneath each chapter, matching the team's approved title page, approval
page, and front matter. The official SJSU generic template
(TEMPLATE_PATH below) is used only as the source of paragraph/heading
*styles* (fonts, spacing, numbering), not its generic chapter titles.

Usage:
    python3 docs/_build_project_report.py

Output:
    docs/Oprina_Project_Report_Draft1.docx
"""

import os

from docx import Document
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER,
)
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches

try:
    from PIL import Image as PILImage
except ImportError:
    PILImage = None

# Styles in the official template carry hidden Word auto-numbering (numId)
# linked to their paragraph style definitions. Because this script already
# writes literal numbers into the heading/caption text (e.g. "Chapter 1.",
# "Figure 1."), leaving that auto-numbering active causes Word to render a
# doubled number ("Chapter 1. Chapter 1. ..."). These styles' numbering is
# stripped at build time so only our literal text numbers appear.
STYLES_TO_STRIP_NUMBERING = ["Heading 1", "Heading 2", "Figure Caption", "table caption"]

# Maximum on-page size for embedded figures, chosen so a tall image cannot
# fill (or nearly fill) a page by itself and separate from its caption.
MAX_IMG_WIDTH_IN = 6.0
MAX_IMG_HEIGHT_IN = 6.2

TEMPLATE_PATH = "/Users/hahaharshi/Downloads/CMPE 295B Final Project Report template.docx"
OUT_PATH = os.path.join(os.path.dirname(__file__), "Oprina_Project_Report_Draft1.docx")
IMG_DIR = os.path.join(os.path.dirname(__file__), "images")

AUTHORS = "Bharath Kumar A, Daniel Scott, Harshitha Vadavalli, Venkata Siva Sai Krishna Prasad Yedupati"
TITLE = "Oprina: Conversational AI Avatar Assistant"

ABSTRACT_TEXT = (
    "Most productivity assistants still require users to switch between separate applications to "
    "manage email and calendar tasks, and typically support only text-only or voice-only interaction, "
    "which limits efficiency when completing multi-step tasks. This project presents Oprina, a "
    "web-based conversational AI assistant that lets a user manage a live Gmail and Google Calendar "
    "account through natural voice conversation with a photorealistic, real-time streaming avatar. "
    "Oprina is built on a multi-agent architecture using Google's Agent Development Kit and Gemini "
    "2.5 Flash, in which a root agent classifies user intent and delegates each request to a "
    "specialized Email agent (34 Gmail tools) or Calendar agent (4 tools); voice input and output are "
    "handled through Google Cloud Speech-to-Text and Text-to-Speech, and the agent system is deployed "
    "on Google Cloud's Vertex AI Agent Engine. The system is secured through OAuth 2.0, encrypted "
    "token storage, and two-layer (application- and database-level) access control. To test whether "
    "this multi-agent design provides a measurable benefit over simpler approaches, Oprina was "
    "compared against a rule-based keyword matcher and a single-agent LLM baseline on an eight-case "
    "Gmail workflow dataset run against the same live, authenticated account. Oprina selected the "
    "expected tool in 75 percent of cases (6 of 8) and was the only one of the three systems able to "
    "handle all eight operation types, compared to 50 percent tool-selection accuracy for the "
    "rule-based baseline and functionally equivalent but differently named tool calls for the "
    "single-agent baseline; this coverage came at a measurably higher median response latency of 7.02 "
    "seconds, compared to 1.83 seconds for the single-agent baseline and under 0.01 seconds for the "
    "local rule-based baseline. Drawn from a single run of eight cases rather than a statistically "
    "powered study, these results are suggestive rather than conclusive, and indicate that multi-agent "
    "routing with constrained, specialized toolsets improves operation coverage and correctness over "
    "simpler architectures, at an explainable latency cost, rather than being a uniformly faster or "
    "more efficient solution in every respect."
)

ACK_TEXT = (
    "The authors are deeply indebted to Professor Andrew Bond for his invaluable "
    "comments and assistance in the preparation of this study."
)

# ---------------------------------------------------------------------------
# Chapter content: list of (chapter_title, [ (section_title, level, [paragraphs / images / tables]) ])
# level: 2 = Heading 2 (x.y), 3 = Heading 3 (x.y.z), 4 = table caption, 5 = image/note block,
#        99 = bare body text directly under the Chapter heading (no sub-heading rendered)
# ---------------------------------------------------------------------------

CHAPTERS = [

("Chapter 1. Introduction", [
 ("1.1 Project Background", 2, []),
 ("1.1.1 Growth of Conversational AI and Voice Interfaces", 3, [
   "Conversational AI assistants have moved from simple command-and-response tools to systems "
   "capable of multi-step reasoning and autonomous tool use. Large language models (LLMs) built on "
   "the transformer architecture (Vaswani et al., 2017) can now plan a task before acting through "
   "chain-of-thought reasoning (Wei et al., 2022) and interleave reasoning with external tool calls "
   "(Yao et al., 2023; Schick et al., 2023), which makes it practical to build assistants that do not "
   "just answer questions but actually complete tasks on a user's behalf, such as reading, drafting, "
   "and sending email or managing a calendar. Mature cloud speech-to-text/text-to-speech pipelines and "
   "real-time streaming avatar platforms have, in the same period, made a consumer-facing, "
   "voice-first, visually embodied assistant feasible to build as a student project rather than "
   "requiring custom research infrastructure.",
 ]),
 ("1.1.2 Challenges in Managing Email and Calendar Tasks", 3, [
   "Despite these advances, most people still manage email and calendar tasks by switching between "
   "several applications, each requiring its own set of manual steps: opening an inbox, scanning "
   "subject lines, composing a reply, then separately opening a calendar to check availability before "
   "replying. This fragmentation is a well-documented productivity and triage problem: email overload "
   "and interruption costs are a long-standing subject of productivity research (Whittaker, Bellotti, "
   "& Gwizdka, 2006; Dabbish & Kraut, 2006), and most existing tools reduce friction only within a "
   "single application rather than across the email-and-calendar workflow as a whole. Oprina targets "
   "this specific gap with a web-based application that lets a user interact with a photorealistic, "
   "voice-driven avatar to manage Gmail and Google Calendar through natural conversation, backed by a "
   "multi-agent system built with Google's Agent Development Kit (ADK) and Gemini 2.5 Flash.",
 ]),
 ("1.2 Problem Statement", 2, []),
 ("1.2.1 Limitations of Traditional Productivity Tools", 3, [
   "Three categories of existing tools each address part of the problem Oprina targets, but, based on "
   "their publicly documented capabilities at the time of this writing, not the full combination. "
   "Email-focused tools (e.g., Gmail Smart Reply, Superhuman, Microsoft Copilot) improve how a user "
   "drafts and organizes email, but are not voice-first and do not reach across into calendar "
   "execution. General-purpose voice assistants (e.g., Siri, Alexa, ChatGPT Voice) can hold a spoken "
   "conversation, but their publicly documented integrations do not generally offer deep, multi-step, "
   "authenticated access into a user's own Gmail account in the way Oprina's Email agent does; most "
   "either do not connect to Gmail at all or support only shallow, single-step actions. Avatar "
   "platforms (e.g., Synthesia, D-ID) can generate a realistic talking face, but are built around "
   "scripted or pre-rendered video rather than a live backend agent that reasons and acts in real time "
   "behind the avatar. This project does not claim to have conducted a formal competitive benchmark of "
   "these products; the characterization above reflects their publicly known feature sets rather than "
   "controlled testing.",
 ]),
 ("1.2.2 Need for a Voice-First Assistant", 3, [
   "Dialog-management research on error handling and intent parsing (McTear, Callejas, & Griol, 2016), "
   "together with research on embodied conversational agents (Cassell et al., 2000; Nass & Brave, "
   "2005), motivates why a voice-first, visually embodied interface, rather than a text-only or "
   "single-step voice command, is a meaningful design choice for this problem domain: a user can issue "
   "an open-ended request and receive a response that is both spoken and visually grounded in an "
   "avatar's reaction, rather than reading a transcript or hearing a single disconnected utterance. "
   "Oprina is positioned at the intersection of email/calendar automation, conversational voice "
   "interfaces, and real-time avatar rendering, a combination not covered by any single category of "
   "existing tool surveyed above.",
 ]),
 ("1.3 Project Objectives and Scope", 2, []),
 ("1.3.1 Project Objectives", 3, [
   "This project draws on and contributes to several areas of study: multi-agent LLM orchestration "
   "(splitting a task across specialized agents with constrained toolsets rather than one "
   "general-purpose model with every tool, following patterns explored in frameworks such as AutoGen "
   "(Wu et al., 2023) and in generative multi-agent simulations (Park et al., 2023)); agentic tool use "
   "(letting an LLM alternate between reasoning and calling external APIs, following the ReAct pattern "
   "of Yao et al., 2023); applied conversational interface design (pairing voice input/output with a "
   "real-time streaming avatar rather than text or audio alone); and applied security engineering for "
   "AI agents that act on real user data (OAuth token handling, encryption, and layered database "
   "access control). The project's core objective is a working system evaluated against meaningful "
   "baselines rather than only demonstrated: a three-way comparison of Oprina's multi-agent "
   "architecture against a rule-based matcher and a single-agent LLM on the same live, "
   "OAuth-connected Gmail account isolates whether an LLM is required at all versus whether "
   "multi-agent routing specifically adds measurable value, which is a more rigorous claim than "
   "asserting the system 'works.'",
 ]),
 ("1.3.2 Project Scope and Limitations", 3, [
   "The implemented scope covers Gmail (34 tools spanning reading, composing, organizing, labeling, "
   "and AI-assisted operations) and Google Calendar (4 tools: create, list, update, delete), accessed "
   "through a web dashboard with live voice input/output and a real-time streaming avatar, secured by "
   "OAuth 2.0 and a two-part data-isolation design described in Chapter 4. The evaluation scope is "
   "narrower than the implementation scope: the quantitative, baseline-referenced comparison reported "
   "in Chapter 6 covers eight Gmail operation cases run once each against a live account; Calendar "
   "operations, cross-agent workflows, and the voice/avatar pipeline are fully implemented and were "
   "verified through live manual testing rather than the same quantitative multi-case comparison. This "
   "distinction between what is implemented and what is quantitatively evaluated is maintained "
   "throughout this report rather than treating project completion as evidence that every component "
   "was benchmarked.",
 ]),
 ("1.4 Contributions", 2, [
   "Oprina's academic contribution is in software engineering integration and empirical evaluation, "
   "not in the design of a new model architecture or training method: it applies established "
   "multi-agent and tool-use techniques to a concrete productivity domain and measures the result. The "
   "project contributes a working, deployed multi-agent system; a three-way empirical comparison "
   "methodology (multi-agent LLM vs. single-agent LLM vs. rule-based matcher) run against a live, "
   "authenticated Gmail account rather than a mocked dataset; and a documented, reproducible evaluation "
   "harness (Chapter 5, Appendix A) that a future project in this space can extend to additional "
   "operations or services.",
 ]),
 ("1.5 Organization of the Report", 2, [
   "The remainder of this report is organized as follows. Chapter 2 reviews related work in "
   "conversational AI assistants, email and calendar automation, and AI avatars. Chapter 3 states the "
   "project's functional and nonfunctional requirements and describes the overall system architecture "
   "and interaction flows. Chapter 4 describes the methods and design used to build the client, "
   "multi-agent backend, data tier, deployment and operations, and integrations/security layer. "
   "Chapter 5 describes the evaluation methodology, environment, and procedures used to test the "
   "system. Chapter 6 reports the functional, usability, and performance results. Chapter 7 discusses "
   "the interpretation, security implications, and lessons learned from those results. Chapter 8 "
   "summarizes the project, assesses how well it met its objectives, and recommends directions for "
   "future work.",
 ]),
]),

("Chapter 2. Related Work", [
 ("2.1 Conversational AI Assistants", 2, []),
 ("2.1.1 Voice-Based Personal Assistants", 3, [
   "General-purpose voice assistants (e.g., Siri, Alexa, ChatGPT Voice) can hold a spoken conversation, "
   "but their publicly documented integrations do not generally offer deep, multi-step, authenticated "
   "access into a user's own Gmail account in the way Oprina's Email agent does; most either do not "
   "connect to Gmail at all or support only shallow, single-step actions. This project does not claim "
   "to have conducted a formal competitive benchmark of these products; the characterization reflects "
   "their publicly known feature sets rather than controlled testing.",
 ]),
 ("2.1.2 Multi-Agent AI Systems", 3, [
   "Oprina's architecture is grounded in multi-agent systems research on role specification and task "
   "handoff, including the AutoGen framework for next-generation LLM applications via multi-agent "
   "conversation (Wu et al., 2023) and generative multi-agent simulations of interactive behavior "
   "(Park et al., 2023), which together form the basis for Oprina's root-agent-to-sub-agent routing "
   "design. Agentic tool use, in which a model alternates between reasoning and invoking external "
   "tools rather than only generating text, follows the ReAct reasoning-and-acting pattern for "
   "tool-augmented LLMs (Yao et al., 2023) and the Toolformer approach to self-taught tool use (Schick "
   "et al., 2023), both of which underpin the design of Oprina's Email and Calendar agent toolsets.",
 ]),
 ("2.2 Email and Calendar Automation", 2, []),
 ("2.2.1 Gmail Integration", 3, [
   "Email-focused tools (e.g., Gmail Smart Reply, Superhuman, Microsoft Copilot) improve how a user "
   "drafts and organizes email, but are not voice-first and do not reach across into calendar "
   "execution. Email overload and interruption costs are a long-standing subject of productivity "
   "research (Whittaker, Bellotti, & Gwizdka, 2006; Dabbish & Kraut, 2006), which motivates automating "
   "triage-style operations (listing, searching, summarizing, replying) rather than only drafting "
   "assistance. Oprina's Email agent builds on this motivation with a 34-tool layer covering reading, "
   "sending, organizing, labeling, and AI-assisted operations such as summarization and sentiment "
   "analysis against the real Gmail API, rather than a drafting-only feature set.",
 ]),
 ("2.2.2 Google Calendar Integration", 3, [
   "Calendar-focused productivity features, including native smartphone calendar applications and "
   "Google Calendar's own scheduling suggestions, primarily automate reminders and conflict detection "
   "within a single calendar application and, based on their publicly documented capabilities, do not "
   "generally expose a conversational interface that lets a user create, modify, or query events "
   "through open-ended natural language tied to the same account used for email. This project does "
   "not claim to have benchmarked these tools directly; the comparison is based on their publicly "
   "known feature sets. Oprina's Calendar agent instead exposes four tools (create, list, update, "
   "delete) through the same multi-agent, voice-driven interface used for Gmail, so a user can "
   "coordinate email and calendar actions (e.g., sending a meeting invitation) in a single "
   "conversation.",
 ]),
 ("2.3 AI Avatars and Human-Computer Interaction", 2, []),
 ("2.3.1 Real-Time Avatar Technologies", 3, [
   "Avatar platforms (e.g., Synthesia, D-ID) can generate a realistic talking face, but are built "
   "around scripted or pre-rendered video rather than a live backend agent that reasons and acts in "
   "real time behind the avatar. Oprina instead uses HeyGen's streaming avatar API specifically because "
   "it provides production-grade, real-time lip-synced video driven by the agent's own live, generated "
   "response rather than a pre-written script, which this project judged necessary for the avatar's "
   "behavior to remain consistent with the Email/Calendar agents' actual actions.",
 ]),
 ("2.3.2 Voice and Avatar-Based Interfaces", 3, [
   "Research on embodied conversational agents (Cassell et al., 2000) and on how voice interfaces "
   "activate social responses in users (Nass & Brave, 2005), together with dialog-management research "
   "on error handling and intent parsing in spoken interfaces (McTear, Callejas, & Griol, 2016), "
   "motivates why a voice-first, visually embodied interface, rather than a text-only or single-step "
   "voice command, is a meaningful design choice for a productivity assistant that takes real, "
   "sometimes irreversible actions (such as sending an email) on a user's behalf.",
 ]),
]),

("Chapter 3. Problem Statement and System Architecture", [
 ("3.1 Functional and Nonfunctional Requirements", 2, []),
 ("3.1.1 User and System Requirements", 3, [
   "Functionally, the system must let an authenticated user manage a live Gmail account (reading, "
   "composing, organizing, and AI-assisted operations) and a live Google Calendar account (creating, "
   "listing, updating, and deleting events) through natural-language voice or typed input, and must "
   "present responses both as text in a conversation thread and as synchronized speech through a "
   "real-time streaming avatar. The system must route each request to the correct specialized agent "
   "(Email or Calendar) without the user having to specify which service they mean, and must ask for "
   "explicit confirmation before taking irreversible actions such as sending an email.",
 ]),
 ("3.1.2 Security, Privacy, and Performance Requirements", 3, [
   "Nonfunctionally, the system must only access a user's Gmail/Calendar data after that user has "
   "explicitly granted OAuth 2.0 consent, must never persist Gmail/Calendar OAuth tokens in plaintext, "
   "and must prevent one authenticated user's session from being able to read or modify another user's "
   "data. Agent responses must return in a time a human conversational partner finds acceptable for a "
   "voice interaction; this report treats this as a measured, reported characteristic (Chapter 6.3) "
   "rather than a fixed numeric target, since the production architecture trades some latency for "
   "broader tool coverage (Chapter 7.1).",
 ]),
 ("3.2 Overall System Architecture", 2, [
   "Oprina is built as a five-layer system. The User Layer is the HeyGen avatar interface, voice "
   "controls, chat display, and OAuth settings panel. The Backend API layer is a FastAPI service "
   "(Python) handling voice processing, session management, and OAuth tokens. The Agent Intelligence "
   "layer is a root agent built with Google's Agent Development Kit and Gemini 2.5 Flash, routing to "
   "an Email agent (34 Gmail tools) or a Calendar agent (4 tools). The External Services layer "
   "comprises Vertex AI, Google Cloud Speech-to-Text/Text-to-Speech, the Gmail and Calendar APIs, and "
   "the HeyGen avatar streaming API. The Database and Auth layer is Supabase/PostgreSQL with "
   "row-level security, plus Google OAuth and JWT-based session management.",
 ]),
 ("3.2.1 Frontend and Backend Components", 3, [
   "The client is a React and TypeScript single-page application with a three-panel dashboard: a "
   "conversation panel, the avatar panel, and a connected-apps settings panel. The backend is "
   "organized in clean-architecture layers: an API layer for HTTP endpoints, a core services layer "
   "for business logic (voice processing, agent orchestration, avatar session tracking), a data layer "
   "using the repository pattern against Supabase, and an integrations layer wrapping third-party "
   "clients such as the Vertex AI agent client.",
 ]),
 ("3.2.2 Agent, Database, and External Services", 3, [
   "The agent layer itself is deployed as a Vertex AI Agent Engine (reasoning engine) resource rather "
   "than run in-process inside the backend; the backend communicates with it over gRPC through the "
   "`vertexai.agent_engines` SDK. Critical external dependencies are Google Cloud Vertex AI (the agent "
   "runtime), the Gmail and Google Calendar APIs (the actual user-facing actions), and the HeyGen "
   "streaming API, which is treated as medium priority since avatar rendering degrades gracefully to "
   "a static fallback if unavailable. The data tier is a Supabase PostgreSQL database holding five "
   "tables: users, sessions, messages, user_avatar_quotas, and avatar_sessions.",
 ]),
 ("Fig1", 5, [("img", "wb1_fig_five_layer.png", "Figure 1. Oprina's five-layer system architecture.")]),
 ("Fig2", 5, [("img", "wb1_fig_architecture_full.png", "Figure 2. Root agent delegation to the Email agent (34 Gmail tools) and Calendar agent (4 tools).")]),
 ("3.3 System Interaction Flows", 2, [
   "Three interaction flows tie the subsystems above together, described in the three subsections "
   "below.",
 ]),
 ("3.3.1 User Authentication and Session Flow", 3, [
   "The frontend authenticates directly against Supabase Auth (login, signup, Google OAuth sign-in), "
   "which issues a JWT; the frontend attaches this JWT to every backend request, and the backend "
   "validates it before performing any Gmail, Calendar, session, or message operation. A new chat "
   "session record is created per conversation, and the backend attempts to create and link a "
   "corresponding Vertex AI agent session to that chat session at creation time.",
 ]),
 ("3.3.2 Voice Request and Response Flow", 3, [
   "The browser captures audio, which is transcribed by Google Cloud Speech-to-Text; the text is sent "
   "to the root agent (Gemini 2.5 Flash via Google ADK), which answers directly for simple queries or "
   "routes by intent to the Email or Calendar agent; the selected sub-agent calls the corresponding "
   "live Gmail/Calendar API; the result is converted back to speech with Google Cloud Text-to-Speech "
   "and rendered through the HeyGen avatar (or a static fallback); and the exchange is persisted to "
   "Supabase.",
 ]),
 ("3.3.3 Gmail and Calendar OAuth Flows", 3, [
   "Each service is connected independently through Google's OAuth 2.0 flow from the Connected Apps "
   "settings panel; on authorization, the backend exchanges the code for access/refresh tokens, "
   "encrypts them, and stores them keyed to the authenticated user.",
 ]),
]),

("Chapter 4. Methods and System Design", [
 ("4.1 User Interface and Voice Interaction", 2, []),
 ("4.1.1 Web Application and Dashboard", 3, [
   "The client is built with React and TypeScript, using Vite as the build tool. React's component "
   "model was chosen because it maps naturally onto the dashboard's three independent, simultaneously "
   "updating panels (conversation, avatar, settings), and TypeScript was chosen to catch integration "
   "errors between the frontend and the backend's API contracts at compile time rather than at "
   "runtime, which matters for a small team iterating quickly. Vite was chosen over older bundlers for "
   "its fast development-server startup and hot-reload speed. The dashboard's three-panel layout was "
   "designed so that a user always has the conversation history, the avatar's live response, and "
   "account/connection status visible simultaneously, rather than requiring navigation between "
   "separate screens. Confirmation prompts (e.g., before sending an email) are surfaced directly in "
   "the conversation thread rather than as a separate modal, keeping the voice-first conversational "
   "model consistent even for higher-stakes actions. The React/TypeScript dashboard, conversation "
   "display, and connected-apps settings panel are implemented and verified live: Gmail/Calendar "
   "connection status is visible and functional through the Connected Apps panel after completing "
   "OAuth.",
 ]),
 ("Fig3", 5, [("img", "Homescreen.png", "Figure 3. Oprina landing page introducing the conversational AI avatar assistant.")]),
 ("4.1.2 Speech Input and Spoken Responses", 3, [
   "Voice capture uses the browser's microphone APIs to record audio, which is streamed to the "
   "backend's voice endpoint; both typed text and spoken voice input are supported in the same "
   "conversation panel, since typed input is useful for precise values (e.g., exact email addresses "
   "or dates) that are error-prone to dictate by voice. Voice input and spoken output are designed "
   "symmetrically: a spoken request is transcribed, routed, and answered, and the answer is converted "
   "back to speech and synchronized with the avatar's rendering, so the avatar's mouth movement and "
   "voice match the agent's actual generated response rather than a pre-written script. A live voice "
   "round trip (microphone capture, transcription, agent response, spoken playback through the avatar) "
   "has been demonstrated end to end on the deployed system.",
 ]),
 ("4.2 Multi-Agent Design", 2, []),
 ("4.2.1 Root Agent and Request Routing", 3, [
   "Agent intelligence is implemented with Google's Agent Development Kit (ADK), using Gemini 2.5 "
   "Flash as the underlying model for both intent routing (the root agent) and tool selection (the "
   "Email and Calendar sub-agents); Gemini 2.5 Flash was chosen over larger Gemini variants for its "
   "lower latency and cost, which is appropriate given that most of Oprina's requests are short, "
   "well-structured tool-selection decisions rather than open-ended generation. The root agent is "
   "designed to do only intent classification and delegation: for simple queries (e.g., the current "
   "date), it answers directly; otherwise, it hands off the request to the Email or Calendar agent "
   "using ADK's `transfer_to_agent` mechanism. Routing is instruction-driven, defined through "
   "natural-language delegation rules and examples in the agent's prompt configuration, rather than "
   "hardcoded if/else intent matching, so routing generalizes to phrasing not explicitly enumerated in "
   "the rules. The root agent and both sub-agents are implemented and deployed to Vertex AI Agent "
   "Engine; a live message has been routed correctly end to end, including a real Gmail send.",
 ]),
 ("4.2.2 Email and Calendar Agents", 3, [
   "The Email agent exposes 34 Gmail tools (reading, composing, organizing, and AI-assisted operations "
   "such as summarization and sentiment analysis); the Calendar agent exposes 4 tools for creating, "
   "updating, deleting, and querying events. Each sub-agent only sees its own constrained toolset by "
   "design, which reduces the chance of silently choosing the wrong tool on an out-of-scope request "
   "compared to a single agent holding every tool (quantified in Chapter 6).",
 ]),
 ("4.2.3 Cross-Agent Workflows", 3, [
   "A small set of cross-agent workflows (e.g., coordinating a meeting by sending a calendar "
   "invitation through email) are implemented as higher-level tool functions that internally call both "
   "the Gmail and Calendar tool layers, coordinated by the root agent.",
 ]),
 ("4.3 Backend and Data Management", 2, []),
 ("4.3.1 API and Service Design", 3, [
   "The backend is a FastAPI (Python) service, chosen for its native async support (useful for "
   "I/O-bound work such as calling Gmail, Calendar, and Vertex AI over the network concurrently), "
   "automatic OpenAPI documentation, and because Python is the same language used by Google's Agent "
   "Development Kit, which keeps the agent and API layers in a single ecosystem rather than requiring "
   "a cross-language boundary. The backend's API and service design follows a clean-architecture "
   "split: an API layer for endpoint handlers (auth, user, sessions, OAuth, voice, avatar), a core "
   "services layer (AgentService, VoiceService, AvatarService, and background token-refresh services), "
   "a data layer (repository classes scoped by authenticated user ID), and an integrations layer "
   "wrapping the Vertex AI agent client, Supabase client, and HeyGen client behind a stable internal "
   "interface, so a failure in one integration degrades gracefully rather than failing the whole "
   "request.",
   "Oprina's agent system is deployed to Google Cloud's Vertex AI Agent Engine as a managed reasoning "
   "engine resource, using `vertexai.agent_engines` for create/update/delete operations; code fixes "
   "are pushed with an in-place `update()` deployment that preserves the existing resource ID so that "
   "nothing downstream (e.g., the backend's `VERTEX_AI_AGENT_ID` configuration) needs to change. The "
   "FastAPI backend that fronts the agent, handles authentication, and manages sessions runs in a "
   "local development environment for the demonstrations and evaluation reported in this document; a "
   "Dockerfile and a documented Cloud Run deployment procedure (`docs/self-hosting.md`) are prepared "
   "for when the backend needs to run as a persistent, publicly reachable service, but that deployment "
   "step itself was not exercised as part of this report. The frontend is a static React/Vite build "
   "that is similarly deployable to a standard static hosting target.",
   "Two reliability issues in the middle tier were identified and fixed over the course of "
   "development, documented here as concrete operational lessons: first, Vertex AI session creation "
   "intermittently failed with a DNS resolution error because the local gRPC client's bundled 'c-ares' "
   "DNS resolver could not correctly query an IPv6 link-local nameserver that the host network "
   "advertised; forcing gRPC to use the native OS resolver (`GRPC_DNS_RESOLVER=native`) resolved this. "
   "Second, the Gmail service client is cached per user to avoid rebuilding an HTTP connection on "
   "every tool call; if that cached connection goes stale (for example, after the hosting environment "
   "idles between agent invocations), every subsequent call reusing it fails with the same low-level "
   "socket error ('Broken pipe'). The fix evicts the cached service and rebuilds it once on the first "
   "such failure before retrying, rather than failing the user-facing request outright. Both issues "
   "were diagnosed directly from backend application logs, which log both the error condition and the "
   "automatic recovery path; with both fixes in place, neither failure mode surfaced during the "
   "evaluation reported in Chapter 6.",
 ]),
 ("4.3.2 User, Session, and Message Storage", 3, [
   "The data tier is a Supabase-managed PostgreSQL database, accessed through the Supabase Python "
   "client, storing five tables: `users` (profile data linked to Supabase Auth identities), `sessions` "
   "(one row per chat session, including the linked Vertex AI session ID once created), `messages` "
   "(one row per user/assistant turn), `user_avatar_quotas` (per-user avatar usage minutes for quota "
   "enforcement), and `avatar_sessions` (individual HeyGen streaming session records). Supabase was "
   "chosen because it bundles a managed Postgres database, an authentication provider, and row-level "
   "security policy enforcement into a single service, which let a small student team get secure, "
   "multi-user data isolation without having to build and operate separate auth and database "
   "infrastructure. Database schema changes are managed as ordered, numbered SQL migration files "
   "under `backend/migrations/`, applied manually through the Supabase SQL Editor and documented in "
   "`docs/local-setup.md`. Figure 5 shows the resulting entity-relationship diagram, generated "
   "directly from the project's SQL migration files.",
 ]),
 ("Fig4", 5, [("img", "middle_tier_components.png", "Figure 4. Backend middle-tier component diagram, derived directly from the backend/app source layout.")]),
 ("Fig5", 5, [("img", "db_er_diagram.png", "Figure 5. Entity-relationship diagram of the Supabase schema, generated from backend/migrations/*.sql.")]),
 ("4.4 Integrations and Security", 2, []),
 ("4.4.1 Google and HeyGen Services", 3, [
   "Voice processing uses Google Cloud Speech-to-Text and Text-to-Speech, chosen for being in the same "
   "cloud ecosystem as Vertex AI and for mature streaming support. The avatar front end is powered by "
   "HeyGen's streaming avatar API, chosen over building custom avatar rendering because it provides "
   "production-grade real-time lip-synced video without requiring the team to implement "
   "computer-graphics or video-streaming infrastructure. Gmail and Calendar actions are performed "
   "through the official `google-api-python-client` library against the Gmail API and Google Calendar "
   "API, authenticated via Google OAuth 2.0. Supabase separately provides the authentication provider "
   "(handling login, signup, and Google OAuth sign-in directly, independent of Gmail/Calendar OAuth) "
   "and issues the JWTs the backend validates on every request. Secrets and environment configuration "
   "(Supabase keys, Google OAuth client credentials, the Vertex AI agent resource ID, and the token "
   "encryption key) are managed through environment files (`.env`) for local development and would "
   "move to a managed secret store if the backend is promoted to a persistent production deployment.",
 ]),
 ("4.4.2 Authentication, OAuth, and Token Protection", 3, [
   "Data isolation and token security are designed in two complementary parts. First, OAuth tokens for "
   "Gmail and Calendar are encrypted at rest and decrypted only at the point of building a live Google "
   "API client object, so that a database compromise alone does not expose usable credentials. Second, "
   "per-user data isolation is enforced in two layers that protect different access paths rather than "
   "one layer simply backing up the other: the backend connects to Supabase using a service-role key, "
   "which bypasses row-level security by design, so for the backend's own queries, isolation is "
   "actually enforced at the application layer, where every repository query is filtered explicitly by "
   "the authenticated user's ID derived from their validated JWT; this is the layer doing the real "
   "work for all traffic that goes through the FastAPI backend. Row-level security (RLS) policies "
   "keyed on `auth.uid()` were additionally added across all five tables, and these protect a "
   "different access path: any future or alternate connection to the database that uses the anonymous "
   "or authenticated Supabase key directly, rather than the backend's service-role connection. Neither "
   "layer is an absolute guarantee on its own: application-layer filtering is only as correct as the "
   "repository code that implements it, and RLS is only effective for the database connections it is "
   "actually enforced on. Row-level security policies were written and applied across all five tables "
   "and verified in the Supabase dashboard.",
 ]),
]),

("Chapter 5. Evaluation Methodology and Materials", [
 ("5.1 Evaluation Objectives", 2, []),
 ("5.1.1 Functional Testing", 3, [
   "The functional testing objective was to verify that Oprina's Email and Calendar agents correctly "
   "select and execute the intended Gmail/Calendar operation for a realistic set of natural-language "
   "requests, and to compare that behavior against two baselines (a rule-based matcher and a "
   "single-agent LLM) on the same live, OAuth-connected account to establish whether a multi-agent "
   "architecture provides measurable benefit over simpler approaches, rather than only confirming that "
   "Oprina itself runs.",
 ]),
 ("5.1.2 Usability and Response Quality", 3, [
   "A second objective was to verify, through live manual testing rather than automated scoring, that "
   "voice input/output and avatar rendering function correctly end to end and produce timely, "
   "synchronized, and recognizable responses for a user interacting with the system by voice, since "
   "response quality for a voice-first, avatar-rendered interaction is not fully captured by a "
   "tool-selection accuracy metric alone.",
 ]),
 ("5.2 Test Environment and Materials", 2, []),
 ("5.2.1 Software and Cloud Services", 3, [
   "All three systems compared in this evaluation (Oprina, a rule-based baseline, and a single-agent "
   "LLM baseline) were tested against the same eight-case email-workflow dataset, against the same "
   "live, OAuth-connected Gmail account, on the same day, to ensure a fair comparison. Oprina was "
   "deployed to Vertex AI Agent Engine (Google Cloud project `gen-lang-client-0656492835`, "
   "`us-central1`) using `gemini-2.5-flash`; Baseline B (single-agent LLM) ran locally in Python 3.11, "
   "calling the Vertex AI Gemini API directly with the same model to isolate architecture rather than "
   "model choice; Baseline A (rule-based) ran entirely locally with no network calls. Reproducing this "
   "environment requires Python 3.11 or later with the project's dependencies installed, a Google "
   "Cloud project with the Vertex AI API enabled, the Oprina agent already deployed to Vertex AI Agent "
   "Engine, a Supabase project with the schema applied, and a Google account with Gmail OAuth tokens "
   "already connected (see Appendix A for exact prerequisites and commands).",
 ]),
 ("Fig6", 5, [("img", "eval_environment_diagram.png", "Figure 6. Evaluation environment: three systems tested against the same live, OAuth-connected Gmail account on the same day.")]),
 ("5.2.2 Test Scenarios and Data", 3, [
   "The eight-case dataset was expanded from an original four-case set (send, list, search, profile) "
   "to add four operation types (reply, mark-as-read, delete, star) specifically to test "
   "generalization beyond each system's original design scope. Baseline A is a Python regex/keyword "
   "matcher with no LLM, representing the 'rule-based email filtering' category of existing tools. "
   "Baseline B is a single Gemini function-calling turn over four declared tools, with no multi-agent "
   "routing or persistent session state, representing an AI-assisted but non-orchestrated tool. Oprina "
   "is evaluated as the full deployed system, routing through the root agent to the Email agent's "
   "complete 34-tool layer.",
 ]),
 ("5.3 Evaluation Procedures", 2, []),
 ("5.3.1 Email Task Evaluation", 3, [
   "Each system was run once per case; latency was measured end to end, from request submission to "
   "final response, inclusive of any model call and any live Gmail API call the system made, with a "
   "single run per case per system; it was not averaged over repeated trials, a limitation discussed "
   "in Chapter 7.1.2. Four distinct criteria were used to assess the systems, kept separate because "
   "they answer different questions rather than being interchangeable measures of the same thing: "
   "exact tool-selection accuracy (whether a system invoked precisely the tool recorded as the "
   "expected answer), capability-adjusted accuracy (additionally crediting a safer but differently "
   "labeled action, such as confirming before an irreversible send), argument accuracy (evaluated only "
   "among cases where the tool itself was selected correctly, checking whether parameters such as "
   "recipients, subject, or search terms matched), and operation coverage (the fraction of the eight "
   "evaluated Gmail operation types a system is even capable of attempting, independent of "
   "correctness).",
 ]),
 ("Fig7", 5, [("img", "eval_procedure_diagram.png", "Figure 7. Evaluation procedure: the 8-case dataset (4 original plus 4 added for generalization), run once per system, scored on 4 criteria.")]),
 ("5.3.2 Calendar Task Evaluation", 3, [
   "The Calendar agent's four tools (create, list, update, and delete events) share the same OAuth, "
   "routing, and tool-execution infrastructure as the Email agent. A manual, live test procedure was "
   "used: a request was sent asking the agent to create a calendar event through the same "
   "OAuth-connected account used for the Gmail evaluation, and the resulting event's creation was "
   "verified directly. An eight-case (or larger) three-way comparative evaluation against the same two "
   "baselines, matching the methodology used for email, was not conducted for the Calendar agent "
   "within the scope of this report; this is recorded as a scope limitation in Chapter 7.1.2.",
 ]),
 ("5.3.3 Voice and Avatar Interaction Evaluation", 3, [
   "Voice and avatar integration were verified through live, manual end-to-end testing rather than "
   "automated scoring: a spoken request was captured through the browser's microphone, transcribed by "
   "Google Cloud Speech-to-Text, routed to the correct agent, converted back to speech with Google "
   "Cloud Text-to-Speech, and rendered through the HeyGen avatar with synchronized audio, with each "
   "stage checked for correct, timely behavior on the deployed system.",
 ]),
]),

("Chapter 6. Results", [
 ("Chapter6Intro", 99, [
   "This chapter reports the functional, usability, and performance results produced by the methods "
   "and procedures described in Chapter 5.",
 ]),
 ("6.1 Functional Test Results", 2, []),
 ("6.1.1 Email Operations", 3, [
   "Table 1 summarizes the head-to-head comparison across all three systems on the eight-case email "
   "dataset.",
 ]),
 ("Table 1. Head-to-head evaluation summary.", 4, [
   ("table", [
     ["System", "Exact tool-match", "Capability-adjusted", "Argument accuracy", "Median latency", "Covers all 8 ops?"],
     ["Baseline A (rule-based)", "50% (4/8)", "50% (4/8)", "100% (4/4)", "<0.01s", "No"],
     ["Baseline B (single-agent LLM)", "0% (naming difference)", "50% (4/8)", "100% (4/4)", "1.83s", "No"],
     ["Oprina (multi-agent)", "75% (6/8)", "100% (8/8)*", "100% (6/6)", "7.02s", "Yes"],
   ]),
 ]),
 ("Chapter6Note1", 5, [
   "*Capability-adjusted credits safer confirm-before-send and message-not-found handling as correct "
   "behavior even where it does not exactly match the dataset's single-shot expected label. This "
   "report treats 75% exact tool-selection accuracy as the primary, more conservative result. On the "
   "four cases added to test generalization (reply, mark-as-read, delete, star), Baseline A defaulted "
   "to its 'list messages' rule on all four because its keyword matcher matches the substring "
   "'message,' producing a silently wrong answer each time. Baseline B has no tool declared for any of "
   "the four and so cannot act on them at all. Oprina selected the correct underlying tool for all four "
   "cases: for the two destructive/identity-dependent cases (reply, mark-as-read against a fabricated "
   "message ID), it reported a clear 'not found' response rather than guessing; for send, it asked for "
   "user confirmation before sending rather than sending immediately, which accounts for the two "
   "non-exact-match cases behind the 75%/100% gap above.",
 ]),
 ("Fig_gen", 5, [("img", "generalization_matrix.png", "Figure 8. Outcome of each system on the four operations added to test generalization (reply, mark-as-read, delete, star).")]),
 ("6.1.2 Calendar Operations", 3, [
   "A manual, live test confirmed that a calendar event can be created end to end through the deployed "
   "agent using the same OAuth-connected account used for the Gmail evaluation, verifying that the "
   "Calendar agent's credential path and tool execution work correctly on real infrastructure. This is "
   "a scope limitation of the evaluation, not of the implementation: Calendar functionality is "
   "complete and operational, but its correctness was validated here through direct manual testing "
   "rather than a quantitative multi-case comparison (see Chapter 7.1.2).",
 ]),
 ("6.1.3 Authentication and Session Handling", 3, [
   "Live OAuth connection and disconnection for both Gmail and Calendar were verified through the "
   "Connected Apps settings panel. Row-level security policies were applied and verified across all "
   "five Supabase tables (`users`, `sessions`, `messages`, `user_avatar_quotas`, `avatar_sessions`), "
   "each keyed to `auth.uid()`.",
 ]),
 ("6.2 User Interaction Results", 2, []),
 ("6.2.1 Voice Recognition and Responses", 3, [
   "A full live voice round trip (microphone capture through Google Cloud Speech-to-Text, agent "
   "routing, and Google Cloud Text-to-Speech playback) was verified manually and functions correctly "
   "on the deployed system.",
 ]),
 ("6.2.2 Avatar Interaction", 3, [
   "The HeyGen avatar renders and speaks responses generated live by the agent system, confirmed on "
  "the deployed dashboard (Figure 9). Connected Gmail and Google Calendar accounts are visible to the "
  "user through the same dashboard after completing OAuth (Figure 10).",
 ]),
 ("Fig6", 5, [("img", "wb2_fig3_avatar_loaded_dashboard.png", "Figure 9. Live dashboard with the HeyGen avatar loaded.")]),
 ("Fig7", 5, [("img", "wb2_fig4_connected_apps.png", "Figure 10. Connected Gmail and Google Calendar via OAuth.")]),
 ("6.3 Performance and Reliability Results", 2, [
   "Figures 11 and 12 summarize tool-selection accuracy and latency across the three systems evaluated "
   "in Section 6.1.1; these measurements are interpreted further in Chapter 7.",
 ]),
 ("Fig8", 5, [("img", "wb2_evaluation_accuracy.png", "Figure 11. Tool-match versus capability-adjusted accuracy across systems.")]),
 ("Fig9", 5, [("img", "wb2_evaluation_latency.png", "Figure 12. Median latency with min/max range across systems.")]),
]),

("Chapter 7. Discussion", [
 ("7.1 Interpretation of Results", 2, []),
 ("7.1.1 Strengths of the System", 3, [
   "Oprina's main measured strength is operation coverage: it is the only one of the three systems "
   "that supports all eight evaluated Gmail operations, because its email agent exposes the same "
   "34-tool layer used in production rather than a small, hand-picked tool subset. Its two "
   "non-exact-match cases (confirm-before-send and a safe refusal on a fabricated message ID) reflect "
   "intentionally safer behavior rather than failure, which is a meaningful distinction for a system "
   "that takes real, sometimes irreversible actions (e.g., sending email) on a user's behalf. This "
   "coverage comes at a measured latency cost: Oprina's median latency (7.02s) is approximately 3.8 "
   "times Baseline B's (1.83s) and far above Baseline A's local, near-instant response, an expected "
   "trade-off of the architecture rather than an unexplained regression, since Oprina's root agent "
   "performs an additional routing/delegation step before the Email agent executes a live Gmail API "
   "call, and all of this happens over a remote Vertex AI Agent Engine round trip rather than an "
   "in-process function call.",
 ]),
 ("Fig_tradeoff", 5, [("img", "coverage_latency_tradeoff.png", "Figure 13. Coverage-vs-latency trade-off across the three systems, from Table 1.")]),
 ("7.1.2 Challenges and Limitations", 3, [
   "Two intermittent reliability issues were identified during development and are relevant to "
   "interpreting these results: Vertex AI session creation intermittently failed with a gRPC DNS "
   "resolution error, and the cached Gmail service client could fail with a stale-connection error "
   "('Broken pipe') after the hosting environment idled between calls (see Section 4.3.1 for the fix "
   "in each case). Both were caught through live, end-to-end testing rather than unit testing. With "
   "both fixes in place, neither failure mode surfaced during the evaluation reported in Chapter 6. "
   "\n\n"
   "There are also limitations to the validity of the evaluation itself that should be weighed when "
   "interpreting the results above: the eight-case sample size is small, and each case was run only "
   "once per system, so latency and borderline tool choices reflect a single sample rather than a "
   "distribution; both baselines cover only four of Oprina's 34 Gmail operations by design, so their "
   "low scores on the four added generalization cases are an expected floor rather than evidence the "
   "baselines are weaker at every task; and the Calendar agent, while fully implemented and manually "
   "verified (Section 6.1.2), was not put through the same quantitative three-way comparison as the "
   "Email agent, so its measured accuracy and latency relative to the two baselines remain unknown "
   "rather than assumed favorable. Given this sample size and single-run design, these results are "
   "best read as a suggestive, directional finding about this architecture rather than a statistically "
   "validated claim of superiority.",
 ]),
 ("7.2 Security and Privacy Considerations", 2, [
   "Chapter 4.4.2 describes the system's two data-isolation layers in technical detail; this section "
   "discusses the risk tradeoffs those design choices represent. Token encryption at rest ensures that "
   "a database compromise alone does not expose usable Gmail/Calendar credentials. Because the backend "
   "connects to Supabase with a service-role key that bypasses row-level security by design, "
   "application-layer `WHERE user_id = ...` filtering, not RLS, is the control that actually protects "
   "the backend's own queries from cross-user access; RLS remains valuable as a separate, "
   "defense-in-depth control for any other access path that might connect to the database directly "
   "with a non-service-role key, but it should not be described as independently guaranteeing "
   "isolation for traffic that goes through the backend. The two reliability fixes described in "
   "Section 4.3.1 also have a security dimension: failing open with a clear, user-visible error (as in "
   "the original 'No agent session found' and 'Broken pipe' failures) is preferable to failing in a "
   "way that silently returns wrong or stale data, even though the team's goal was to eliminate those "
   "failures entirely rather than rely on them failing safely.",
 ]),
 ("Fig_isolation", 5, [("img", "data_isolation_layers.png", "Figure 14. The two complementary, independent data-isolation layers and which access path each one protects.")]),
 ("7.3 Lessons Learned and Future Improvements", 2, [
   "Three practical lessons emerged from this project that go beyond the headline evaluation numbers. "
   "First, evaluating against meaningful baselines, not just demonstrating that the system works, was "
   "essential to understanding what the multi-agent architecture actually buys: operation coverage, at "
   "a measurable latency cost, rather than an unqualified improvement; this comparison was run on only "
   "eight cases with a single trial per case, so it is presented as a directional, practically "
   "meaningful result from this project's own testing rather than a statistically validated claim of "
   "superiority over the baselines. Second, reliability bugs in cloud-integration code (DNS "
   "resolution, stale cached connections) are easy to miss in a short demo but surface immediately "
   "under realistic, intermittent network conditions; both were caught during live testing rather "
   "than unit testing, which suggests that end-to-end live testing should happen earlier and more "
   "frequently in projects of similar scope. Third, reproducibility work (fixing missing dependency "
   "declarations and gaps in the local setup guide) is unglamorous but directly affects whether the "
   "rest of the team, and ultimately an evaluator, can actually run the system; treating this as a "
   "continuous engineering responsibility, rather than a one-time cleanup task, was one of the "
   "project's practical takeaways.",
 ]),
]),

("Chapter 8. Conclusion", [
 ("8.1 Summary of the Project", 2, [
   "Oprina is a multi-agent, voice-driven conversational assistant that connects a photorealistic "
   "streaming avatar to live Gmail and Google Calendar access through a Google ADK-based agent system "
   "deployed on Vertex AI Agent Engine. A root agent performs intent classification and delegates to a "
   "specialized Email agent (34 Gmail tools) or Calendar agent (4 tools); voice input and output are "
   "handled through Google Cloud Speech-to-Text/Text-to-Speech; and the system is secured through "
   "OAuth 2.0, encrypted token storage, application-layer authorization, and database-level row-level "
   "security as a separate, additional control. The system was evaluated against a rule-based baseline "
   "and a single-agent LLM baseline on the same eight-case, live-Gmail-account dataset.",
 ]),
 ("8.2 Achievement of Project Objectives", 2, [
   "Against the project's objectives (Chapter 1.3.1): the multi-agent routing system is implemented "
   "and has been verified through live, end-to-end testing; the voice pipeline and avatar front end "
   "are implemented and verified live; security measures are implemented and applied across the "
   "system, including OAuth 2.0, token encryption at rest, application-layer authorization that "
   "filters every repository query by the authenticated user's ID (the control that actually protects "
   "the backend's own service-role queries), and database-level row-level security policies as a "
   "separate, additional control for any access path outside the backend's service-role connection; "
   "and the agent layer is deployed to Vertex AI Agent Engine and used for all live testing and "
   "evaluation reported here. Comparative, baseline-referenced evaluation was completed for the "
   "email-operations dataset against a rule-based matcher and a single-agent LLM. The Calendar agent "
   "and cross-agent workflows are fully implemented and were verified manually, but were not carried "
   "through the same quantitative three-way comparison; this is recorded as a scope limitation of the "
   "evaluation, not of the implementation (Section 7.1.2). Within the scope that was evaluated, the "
   "results support the project's core hypothesis that multi-agent routing with constrained, "
   "specialized toolsets improved operation coverage over both a rule-based matcher and a single-agent "
   "LLM, at a measurable and explainable latency cost, rather than being an unqualified improvement on "
   "every dimension. Because this comparison was run on only eight cases with a single trial per case, "
   "it is presented as a directional, practically meaningful result from this project's own testing, "
   "not as a statistically validated claim of superiority over the baselines.",
 ]),
 ("8.3 Future Work", 2, [
   "Based on the threats to validity identified in Chapter 7.1.2, the following directions are "
   "recommended for continued work: extend the live three-way evaluation to the calendar and "
   "cross-agent datasets that already exist in the evaluation harness, with repeated runs per case to "
   "report latency and tool-choice variance rather than single-sample results; harden backend "
   "authentication, error handling, and deployment for Google Cloud Run; complete voice and avatar "
   "integration testing under realistic, variable network conditions; design and run a small user "
   "study (with IRB/consent preparation) to measure task success, perceived latency, and user trust in "
   "the confirm-before-send pattern; and, only after the Gmail/Calendar paths are stable and "
   "evaluated, consider expansion to additional productivity services. Continued attention to "
   "reproducibility, such as keeping dependency declarations and the local setup guide in sync with "
   "the actual codebase, is recommended as an ongoing practice rather than a one-time task. More "
   "broadly, this project suggests a useful research direction for the agentic-AI community: measuring "
   "multi-agent systems against single-agent and non-LLM baselines on the same live, authenticated "
   "task set, rather than evaluating multi-agent systems in isolation.",
 ]),
]),
]

GLOSSARY = [
 ("ADK (Agent Development Kit)", "Google's framework for building and orchestrating LLM-based agents, including multi-agent delegation."),
 ("Agentic system", "An AI system in which a language model alternates between reasoning and invoking external tools/APIs to complete a task, rather than only generating text."),
 ("ASR", "Automatic Speech Recognition; converts spoken audio into text (speech-to-text)."),
 ("Gemini", "Google's family of large language models; Oprina uses Gemini 2.5 Flash for agent reasoning and routing."),
 ("JWT", "JSON Web Token; a signed token used to authenticate API requests after a user logs in."),
 ("LLM", "Large Language Model; a neural network trained on large text corpora, used here for intent routing and tool selection."),
 ("Multi-agent system", "An architecture in which multiple specialized AI agents, each with a constrained role and toolset, collaborate to complete a task, rather than one general-purpose agent."),
 ("OAuth 2.0", "An industry-standard authorization protocol used here to let Oprina access a user's Gmail/Calendar with their explicit, revocable consent."),
 ("ReAct", "Reason+Act; a prompting/agent pattern in which a model interleaves reasoning steps with tool calls."),
 ("RLS (Row-Level Security)", "A PostgreSQL/Supabase feature that restricts which rows a given database query can see or modify, based on the authenticated user, enforced at the database layer."),
 ("Root agent", "The top-level agent in Oprina's architecture responsible for intent classification and delegating requests to the Email or Calendar sub-agent."),
 ("STT / TTS", "Speech-to-Text and Text-to-Speech; the Google Cloud services used for Oprina's voice input and spoken output."),
 ("Sub-agent", "A specialized agent (Email agent or Calendar agent) that receives delegated requests from the root agent and operates over a constrained toolset."),
 ("Vertex AI Agent Engine", "Google Cloud's managed runtime for deploying and serving agent applications (also called a Reasoning Engine); Oprina's agent system is deployed here rather than run in-process."),
]

REFERENCES = [
 "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30.",
 "Wei, J., Wang, X., Schuurmans, D., Bosma, M., Ichter, B., Xia, F., Chi, E., Le, Q., & Zhou, D. (2022). Chain-of-thought prompting elicits reasoning in large language models. Advances in Neural Information Processing Systems, 35.",
 "Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023). ReAct: Synergizing reasoning and acting in language models. International Conference on Learning Representations (ICLR).",
 "Schick, T., Dwivedi-Yu, J., Dessì, R., Raileanu, R., Lomeli, M., Zettlemoyer, L., Cancedda, N., & Scialom, T. (2023). Toolformer: Language models can teach themselves to use tools. Advances in Neural Information Processing Systems, 36.",
 "Wu, Q., Bansal, G., Zhang, J., Wu, Y., Li, B., Zhu, E., Jiang, L., Zhang, X., Zhang, S., Liu, J., Awadallah, A. H., White, R. W., Burger, D., & Wang, C. (2023). AutoGen: Enabling next-gen LLM applications via multi-agent conversation. arXiv preprint arXiv:2308.08155.",
 "Park, J. S., O'Brien, J., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). Generative agents: Interactive simulacra of human behavior. Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology (UIST).",
 "Whittaker, S., Bellotti, V., & Gwizdka, J. (2006). Email in personal information management. Communications of the ACM, 49(1), 68-73.",
 "Dabbish, L. A., & Kraut, R. E. (2006). Email overload at work: An analysis of factors associated with email strain. Proceedings of the 2006 ACM Conference on Computer Supported Cooperative Work (CSCW).",
 "McTear, M., Callejas, Z., & Griol, D. (2016). The conversational interface: Talking to smart devices. Springer.",
 "Cassell, J., Sullivan, J., Prevost, S., & Churchill, E. (Eds.). (2000). Embodied conversational agents. MIT Press.",
 "Nass, C., & Brave, S. (2005). Wired for speech: How voice activates and advances the human-computer relationship. MIT Press.",
]

APPENDIX_TEXT = [
 "Appendix A. Evaluation Reproduction Commands",
 "This appendix lists the prerequisites and commands needed to reproduce the eight-case, three-way "
 "comparison reported in Chapter 6, based directly on this project's own setup documentation "
 "(docs/local-setup.md) and the usage instructions documented in each evaluation script's own "
 "docstring (oprina/eval/run_rule_based_comparison.py, run_baseline_comparison.py, "
 "run_oprina_live_comparison.py).",
 "Prerequisites:",
 "Python 3.11 or later, with the project's virtual environment created and activated and "
 "requirements.txt installed (see docs/local-setup.md, Step 1). A Google Cloud project with the "
 "Vertex AI API enabled and gcloud authenticated (docs/local-setup.md, Step 2). The Oprina agent "
 "already deployed to Vertex AI Agent Engine, with a resource ID available (docs/local-setup.md, "
 "Step 7). A Supabase project with all backend/migrations/*.sql files applied (docs/local-setup.md, "
 "Step 8). A connected Google account with Gmail OAuth tokens already linked to a specific user ID "
 "through the normal OAuth flow, since the live Oprina and single-agent-LLM baseline runs both act "
 "on a real Gmail inbox rather than a mock one; the rule-based baseline has no external dependencies "
 "and requires no live credentials.",
 "Environment variables required before running the live baseline and the Oprina live comparison "
 "(not required for the credential-free rule-based baseline):",
]
APPENDIX_CODE_ENV = [
 "export GOOGLE_CLOUD_PROJECT=<your Google Cloud project ID>",
 "export GOOGLE_CLOUD_LOCATION=us-central1",
 "export BASELINE_TEST_USER_ID=<a user_id with connected Gmail OAuth tokens>",
 "export OPRINA_LIVE_TEST_USER_ID=<a user_id with connected Gmail OAuth tokens>",
]
APPENDIX_TEXT_2 = [
 "Reproduction commands, run from the repository root with the virtual environment active:",
]
APPENDIX_CODE = [
 "python3 -m oprina.eval.run_rule_based_comparison",
 "python3 -m oprina.eval.run_baseline_comparison",
 "python3 -m oprina.eval.run_oprina_live_comparison",
]
APPENDIX_TEXT_3 = [
 "Each command writes its results to a JSON file under oprina/eval/data/ "
 "(rule_based_comparison_results.json, baseline_comparison_results.json, and "
 "oprina_live_comparison_results.json respectively), matching the files this report's Chapter 6 "
 "numbers were drawn from. Because the live baseline and Oprina comparisons act on a real, "
 "authenticated Gmail account, re-running them against a different connected account or at a "
 "different time may not reproduce the exact same latency or wording, though the underlying tool "
 "selection and coverage behavior documented in Chapter 6 is expected to be consistent.",
]


def disable_style_numbering(doc, style_names):
    """Remove the inherited w:numPr auto-numbering from the given paragraph
    styles so our own literal chapter/figure/table numbers are not doubled
    by Word's own list-numbering engine. Style name matching is
    case-insensitive because the template stores some style names in
    lowercase (e.g. 'heading 1') even though python-docx's style-name API
    is case-insensitive when you look styles up by name."""
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    targets = {n.lower() for n in style_names}
    stripped = []
    for style in doc.styles.element.findall(f"{W}style"):
        name_el = style.find(f"{W}name")
        if name_el is None:
            continue
        name_val = name_el.get(f"{W}val")
        if name_val is None or name_val.lower() not in targets:
            continue
        ppr = style.find(f"{W}pPr")
        if ppr is None:
            continue
        numpr = ppr.find(f"{W}numPr")
        if numpr is not None:
            ppr.remove(numpr)
            stripped.append(name_val)
    missing = targets - {s.lower() for s in stripped}
    if missing:
        print("WARNING: could not find/strip numbering for styles:", missing)


def enable_auto_update_fields(doc):
    """Tell Word to automatically recalculate all fields (TOC, List of
    Figures, List of Tables) the moment the document is opened, so the
    reader does not have to manually right-click -> Update Field."""
    settings = doc.settings.element
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    if settings.find(f"{W}updateFields") is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)


def fit_image_box(path, max_w_in, max_h_in):
    """Return (width, height) in inches that fit the image's real aspect
    ratio inside the given bounding box, so a tall image cannot occupy a
    full page by itself and separate from its caption."""
    if PILImage is None:
        return Inches(max_w_in), None
    with PILImage.open(path) as im:
        px_w, px_h = im.size
    aspect = px_h / px_w
    width_in = max_w_in
    height_in = width_in * aspect
    if height_in > max_h_in:
        height_in = max_h_in
        width_in = height_in / aspect
    return Inches(width_in), Inches(height_in)


def set_cell_text(cell, text, bold=False):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.bold = bold


def add_table(doc, rows):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid" if "Table Grid" in [s.name for s in doc.styles] else table.style
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            set_cell_text(table.rows[r].cells[c], val, bold=(r == 0))
    doc.add_paragraph("")


def compute_page_map():
    """Render the independent reportlab reference PDF (same CHAPTERS content,
    its own layout engine) and scan its real pages to find a best-effort
    page number for every chapter/section heading, figure caption, and
    table caption. This lets the DOCX's Table of Contents / List of Figures
    / List of Tables be pre-populated with real, plausible page numbers
    that render correctly in every viewer, not only in real Microsoft Word
    (which is the only application that actually recalculates an OOXML TOC
    field on its own). The field is still marked auto-updating, so opening
    the file in real Word will overwrite these with its own exact numbers;
    this function only guarantees the document is never blank elsewhere.
    Returns a lookup function `find_page(text) -> int | None`."""
    import importlib
    import fitz

    pdf_mod = importlib.import_module("_build_project_report_pdf")
    pdf_mod.build()
    pdf_doc = fitz.open(pdf_mod.OUT_PATH)
    def norm(s):
        # Collapse all whitespace (including line wraps inside a caption
        # that happened to break across two PDF lines) to single spaces so
        # substring matching is not defeated by incidental line wrapping.
        return " ".join(s.split())

    page_texts = [norm(pdf_doc[i].get_text()) for i in range(pdf_doc.page_count)]
    pdf_doc.close()

    # Real chapter content starts strictly after the "List of Tables" page,
    # so searching from there avoids matching that same heading/caption text
    # where it is merely *listed* on the TOC/LOF/LOT pages themselves.
    start_page = 0
    for i, t in enumerate(page_texts):
        if "List of Tables" in t:
            start_page = i + 1
            break

    def find_page(text):
        needle = norm(text)
        for i in range(start_page, len(page_texts)):
            if needle in page_texts[i]:
                return i + 1  # 1-indexed page number
        return None

    return find_page


def add_static_field_list(doc, field_code, entries, body_style="Normal"):
    """Insert a real Word field (TOC/LOF/LOT) whose *cached result* is a set
    of ordinary, fully-styled paragraphs (text + right dot-leader tab + page
    number), rather than a single placeholder run. A field's cached result
    is valid across multiple paragraphs in OOXML (this is exactly how a real
    Word-generated, already-updated TOC looks), so: any viewer that doesn't
    evaluate fields (Preview, Pages, Google Docs, a raw text import) shows
    this real, readable, numbered content; real Microsoft Word still
    recognizes the field and recalculates it to its own exact values on open
    because `enable_auto_update_fields` sets <w:updateFields/>.
    `entries` is a list of (text, page_number_or_None, indent_level) tuples.
    """
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

    # Field-begin paragraph: begin/instrText/separate only, no visible text.
    p_begin = doc.add_paragraph()
    run = p_begin.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = field_code
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)

    # Cached result: one real paragraph per entry, each individually
    # indented by level and right-tabbed to its page number with a dot
    # leader, exactly like a normal, already-updated Word TOC.
    for text, page, level in entries:
        p = doc.add_paragraph(style=body_style)
        pf = p.paragraph_format
        pf.tab_stops.add_tab_stop(Inches(6.3), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        pf.left_indent = Inches(0.25 * level)
        p.add_run(text)
        p.add_run("\t")
        p.add_run(str(page) if page is not None else "")

    # Field-end paragraph.
    p_end = doc.add_paragraph()
    run_end = p_end.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def add_field(paragraph, field_code):
    """Insert a Word field (e.g. TOC) into a paragraph."""
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = field_code
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_text = OxmlElement("w:t")
    fld_text.text = "Right-click and choose 'Update Field' to generate."
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_element = run._r
    r_element.append(fld_begin)
    r_element.append(instr)
    r_element.append(fld_sep)
    r_element.append(fld_text)
    r_element.append(fld_end)


def build():
    doc = Document(TEMPLATE_PATH)

    # Strip hidden auto-numbering from styles before writing any content, and
    # tell Word to auto-refresh the TOC / List of Figures / List of Tables
    # fields the moment the document is opened.
    disable_style_numbering(doc, STYLES_TO_STRIP_NUMBERING)
    enable_auto_update_fields(doc)

    # Remove all existing body paragraphs/tables (keep styles/sections intact).
    body = doc.element.body
    for child in list(body):
        if child.tag.endswith("}sectPr"):
            continue
        body.remove(child)

    # ---------------- Title page ----------------
    doc.add_paragraph(TITLE, style="Project Title")
    doc.add_paragraph("A Project Report", style="Centered")
    doc.add_paragraph("Presented to", style="Centered")
    doc.add_paragraph("The Faculty of the College of Engineering", style="Centered")
    doc.add_paragraph("San Jose State University", style="Centered")
    doc.add_paragraph("In Partial Fulfillment", style="Centered")
    doc.add_paragraph("Of the Requirements for the Degree", style="Centered")
    doc.add_paragraph("Master of Science in Software Engineering", style="Centered")
    doc.add_paragraph("By", style="Centered")
    doc.add_paragraph(AUTHORS, style="Centered")
    doc.add_paragraph("December 2026", style="Centered")
    doc.add_page_break()

    doc.add_paragraph("Copyright \u00a9 2026", style="Copyright")
    doc.add_paragraph(AUTHORS, style="Copyright")
    doc.add_paragraph("ALL RIGHTS RESERVED", style="Copyright")
    doc.add_page_break()

    # Canvas assignment "Submit Final Project Report (Group)" explicitly
    # requires the PDF to include "only your advisor's signature" -- so this
    # approval page is trimmed to Andrew Bond alone, rather than the full
    # three-signature (advisor / director / department chair) university
    # thesis template. A real signature still needs to be collected from him
    # before this PDF is submitted; this only fixes the page layout.
    doc.add_paragraph("APPROVED", style="Approval Heading")
    doc.add_paragraph("Andrew Bond, Project Advisor", style="Signature")
    doc.add_page_break()

    doc.add_paragraph("ABSTRACT", style="Abstract Title")
    doc.add_paragraph(TITLE, style="Centered")
    doc.add_paragraph(f"By {AUTHORS}", style="Centered")
    doc.add_paragraph(ABSTRACT_TEXT, style="Indented Paragraph")
    doc.add_page_break()

    doc.add_paragraph("Acknowledgments", style="Ack Heading")
    doc.add_paragraph(ACK_TEXT, style="Indented Paragraph")
    doc.add_page_break()

    # ---------------- Page-number map (for TOC / LOF / LOT below) ----------
    # Built from an independently-rendered reference PDF of the same content
    # so the fields below are never blank, in any viewer, even before a real
    # Word recalculation. See compute_page_map()'s docstring for the method
    # and its limits.
    find_page = compute_page_map()

    toc_entries = []
    for chap_title, sections in CHAPTERS:
        toc_entries.append((chap_title, find_page(chap_title), 0))
        for sec_title, level, _items in sections:
            if level in (2, 3) and sec_title.strip():
                toc_entries.append((sec_title, find_page(sec_title), 1 if level == 2 else 2))
    for label in ("Glossary", "References", "Appendices"):
        toc_entries.append((label, find_page(label), 0))

    fig_entries = []
    tab_entries = []
    for _chap_title, sections in CHAPTERS:
        for sec_title, level, items in sections:
            if level == 5:
                for item in items:
                    if isinstance(item, tuple) and item[0] == "img":
                        cap = item[2]
                        fig_entries.append((cap, find_page(cap), 0))
            elif level == 4:
                tab_entries.append((sec_title, find_page(sec_title), 0))

    # ---------------- Table of contents (real Word field, pre-populated) ---
    doc.add_paragraph("Table of Contents", style="TOC Header")
    add_static_field_list(doc, r'TOC \o "1-3" \h \z \u', toc_entries)
    doc.add_page_break()

    doc.add_paragraph("List of Figures", style="List of Figs Heading")
    add_static_field_list(doc, r'TOC \h \z \c "Figure"', fig_entries)
    doc.add_page_break()

    doc.add_paragraph("List of Tables", style="List of Tabs Heading")
    add_static_field_list(doc, r'TOC \h \z \c "Table"', tab_entries)
    # NOTE: no explicit page break here. The "heading 1" style used for every
    # chapter title carries its own built-in pageBreakBefore, so inserting an
    # explicit break here as well would produce a blank page before Chapter 1
    # (two page breaks in a row: this one, then the style's own).

    # ---------------- Chapters ----------------
    for chap_title, sections in CHAPTERS:
        doc.add_paragraph(chap_title, style="Heading 1")
        for sec_title, level, items in sections:
            if level in (2, 3):
                style = "Heading 2" if level == 2 else "Heading 3"
                doc.add_paragraph(sec_title, style=style)
                for item in items:
                    if isinstance(item, str):
                        doc.add_paragraph(item, style="Normal")
            elif level == 4:
                cap_p = doc.add_paragraph(sec_title, style="table caption")
                cap_p.paragraph_format.keep_with_next = True
                for item in items:
                    if isinstance(item, tuple) and item[0] == "table":
                        add_table(doc, item[1])
            elif level == 99:
                # Bare body text directly under the Chapter (Heading 1), no sub-heading.
                for item in items:
                    if isinstance(item, str):
                        doc.add_paragraph(item, style="Normal")
            elif level == 5:
                for item in items:
                    if isinstance(item, tuple) and item[0] == "img":
                        _, fname, caption = item
                        path = os.path.join(IMG_DIR, fname)
                        if os.path.exists(path):
                            w, h = fit_image_box(path, MAX_IMG_WIDTH_IN, MAX_IMG_HEIGHT_IN)
                            if h is not None:
                                doc.add_picture(path, width=w, height=h)
                            else:
                                doc.add_picture(path, width=w)
                            img_p = doc.paragraphs[-1]
                            img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            # Keep the image glued to its caption so the two
                            # never split across a page boundary.
                            img_p.paragraph_format.keep_with_next = True
                            # CRITICAL: the "Normal" style in this template
                            # has a fixed, exact line height (~28pt) meant
                            # for body text. An inline picture dropped into a
                            # paragraph that inherits this exact line height
                            # gets visually clipped/cropped by Word to that
                            # tiny line box instead of expanding the line to
                            # fit the image. Overriding the rule to SINGLE
                            # here lets the line grow to the image's real
                            # height so the full image renders uncropped.
                            img_p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                        cap = doc.add_paragraph(caption, style="Figure Caption")
                        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    elif isinstance(item, str):
                        doc.add_paragraph(item, style="Normal")
        # NOTE: no explicit page break here between chapters. "heading 1"
        # already forces a page break before every chapter title via its own
        # pageBreakBefore style property; adding another explicit break here
        # would double up and leave a blank page between every chapter.

    # ---------------- Glossary ----------------
    # Glossary Heading does NOT have pageBreakBefore, so this explicit break
    # is required (and is not doubled, unlike the chapter-to-chapter case).
    doc.add_page_break()
    doc.add_paragraph("Glossary", style="Glossary Heading")
    for term, definition in GLOSSARY:
        p = doc.add_paragraph(style="Normal")
        r = p.add_run(term + ": ")
        r.bold = True
        p.add_run(definition)
    doc.add_page_break()

    # ---------------- References ----------------
    doc.add_paragraph("References", style="Ref Heading")
    for ref in REFERENCES:
        doc.add_paragraph(ref, style="Reference Entry")
    # NOTE: no explicit page break here. "Appendix Heading" carries its own
    # pageBreakBefore, same as "heading 1" above; an explicit break here
    # would double up and leave a blank page before the Appendices.

    # ---------------- Appendices ----------------
    doc.add_paragraph("Appendices", style="Appendix Heading")
    for t in APPENDIX_TEXT:
        doc.add_paragraph(t, style="Normal")
    for c in APPENDIX_CODE_ENV:
        doc.add_paragraph(c, style="Code")
    for t in APPENDIX_TEXT_2:
        doc.add_paragraph(t, style="Normal")
    for c in APPENDIX_CODE:
        doc.add_paragraph(c, style="Code")
    for t in APPENDIX_TEXT_3:
        doc.add_paragraph(t, style="Normal")

    doc.save(OUT_PATH)
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    build()
