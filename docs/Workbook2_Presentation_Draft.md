# Workbook 2 Presentation - Final 5-Slide Script

Use this as the final content plan for a 5-slide presentation. Keep each slide visually light:
1 main visual, 3-4 bullets maximum, and short spoken explanation.

## Slide 1 - Project and Goal

**Slide title:** Oprina: Voice-Enabled AI Assistant for Gmail and Google Calendar

**Put on slide:**
- Multi-agent assistant for Gmail and Google Calendar
- Voice input, tool execution, spoken response, and avatar output
- Built with React, FastAPI, Supabase, Google ADK, Vertex AI, Gmail/Calendar APIs
- Workbook 2 focus: implementation evidence, evaluation, and schedule progress

**Best visual:**
- `docs/images/Oprina_Architecture_Diagram.drawio.png`

**What to say:**
\"Oprina is a voice-enabled AI assistant that helps a user manage Gmail and Google Calendar tasks. The system combines a frontend, backend, database, Google ADK agents, and Google APIs. In Workbook 2, the goal was not just to describe the design, but to show real technical progress, run baselines, and report actual evaluation results.\"

## Slide 2 - System Design and Live Prototype

**Slide title:** System Design and Live Prototype

**Put on slide:**
- Root agent routes requests to `email_agent` and `calendar_agent`
- `email_agent`: 34 Gmail tools
- `calendar_agent`: 4 Calendar tools
- Live prototype verified: input -> routing -> Gmail tool call -> real email delivery

**Best visuals:**
- `docs/images/wb2_fig3_avatar_loaded_dashboard.png`
- `docs/images/wb2_fig4_connected_apps.png`

**What to say:**
\"The current prototype already supports the core request path. A root agent routes requests to specialized sub-agents for email and calendar tasks. The system also integrates speech-to-text, text-to-speech, and the avatar interface. During this period, the live prototype was verified with real OAuth-connected Gmail and Calendar accounts, and a real email was sent successfully through the deployed agent.\"

## Slide 3 - Evaluation Setup and Baselines

**Slide title:** Evaluation Setup and Baselines

**Put on slide:**
- Compared 3 systems on the same 8-case email workflow dataset
- **Oprina:** full multi-agent assistant
- **Baseline A:** rule-based keyword matcher
- **Baseline B:** single-agent Gemini function-calling assistant

**Best visual:**
- `docs/images/wb2_fig1_confirm_before_send.png`

**What to say:**
\"To evaluate Oprina, I compared it against two baselines. Baseline A is a rule-based system with no LLM reasoning, and Baseline B is a single-agent LLM assistant without multi-agent orchestration. All three systems were tested on the same expanded 8-case email dataset to compare tool selection, argument handling, and latency under the same conditions.\"

## Slide 4 - Evaluation Results

**Slide title:** Evaluation Results

**Put on slide:**
- Baseline A: 100% on original 4 cases, 50% on expanded 8-case set
- Baseline B: 50% overall functional accuracy
- Oprina: 75% exact tool-match accuracy, 100% coverage across all 8 operation types
- Real Gmail send verified through the deployed system

**Best visuals:**
- `docs/images/wb2_evaluation_accuracy.png`
- `docs/images/wb2_evaluation_latency.png`
- `docs/images/wb2_fig2_email_sent_success.png`

**What to say:**
\"The results show why the multi-agent design matters. The rule-based baseline fails once the tasks become less predictable. The single-agent baseline reasons better, but it only supports a limited set of operations. Oprina achieved 75% exact tool-match accuracy and, more importantly, handled all 8 requested operation types. It also completed a real Gmail send through the deployed system, which is strong evidence that the architecture works beyond a simulated setup.\"

## Slide 5 - Progress and Semester B Plan

**Slide title:** Progress Summary and Next Steps

**Put on slide:**
- Completed this period: baselines, live comparison, RLS migration, OAuth verification, voice/avatar pipeline verification
- Achieved first live end-to-end run ahead of part of the original Semester A plan
- Semester B: extend evaluation, harden deployment, complete user study, final report, and presentation

**Best visuals:**
- `docs/images/wb2_gantt_semester_a.png`
- `docs/images/wb2_gantt_semester_b.png`

**What to say:**
\"This period produced real implementation evidence, not only design progress. Two baselines were built and executed, the live system was tested end-to-end, and the security and evaluation infrastructure were strengthened. For Semester B, the next steps are to extend evaluation to calendar and cross-agent workflows, harden deployment and backend behavior, and complete the user study and final project report. Overall, Workbook 2 shows that the project is on a strong technical path with verified progress.\"

## Final Presentation Rules

- Keep the presentation to 5 slides only.
- Do not overload slides with text; let the visuals carry part of the explanation.
- On Slide 4, say **75% exact tool-match accuracy** as the main metric.
- Use the Gmail success screenshot as a credibility anchor.
- Keep the tone factual and confident, not exaggerated.
