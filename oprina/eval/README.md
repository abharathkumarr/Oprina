# Oprina Agent Evaluation

This folder contains evaluation tests for the Oprina email and calendar agents.

## What's Included

- **test_eval.py**: Main test file that runs evaluations
- **data/**: Test data files containing conversation scenarios

### Test Files

1. **email_workflows.test.json**: Tests email operations like sending, reading, organizing emails
2. **calendar_workflows.test.json**: Tests calendar operations like creating, updating, deleting events
3. **cross_agent_workflows.test.json**: Tests complex workflows that use both email and calendar agents

## How to Run Tests

### Run All Tests
```bash
cd oprina
python -m pytest eval/test_eval.py
```

### Run Individual Test Categories

**Email tests only:**
```bash
python -m pytest eval/test_eval.py::test_email_workflows
```

**Calendar tests only:**
```bash
python -m pytest eval/test_eval.py::test_calendar_workflows
```

**Cross-agent workflow tests:**
```bash
python -m pytest eval/test_eval.py::test_cross_agent_workflows
```

## Test Structure

Each test file contains:
- **eval_cases**: Different scenarios to test
- **conversation**: User requests and expected agent responses
- **tool_uses**: Which tools the agent should use
- **session_input**: Initial state for the test

## Requirements

- Python environment with required dependencies
- Gmail and Calendar API credentials configured
- ADK (Agent Development Kit) properly installed

## Test Scenarios

### Email Tests
- Sending emails
- Listing recent emails
- Searching and organizing emails
- AI-powered email generation and analysis

### Calendar Tests
- Creating calendar events
- Listing events for specific date ranges
- Updating existing events
- Deleting events
- Recurring event management

### Cross-Agent Tests
- Coordinating email and calendar for meeting scheduling
- Processing emails to create calendar events
- Managing deadlines across both systems

## Live Comparison Scripts (Final Report Evaluation)

In addition to the pytest harness above, this folder contains three standalone
scripts used to produce the three-way comparison reported in the final
project report (Oprina vs. a single-agent LLM baseline vs. a rule-based
keyword matcher, evaluated on the same 8-case Gmail workflow dataset):

- **`run_rule_based_comparison.py`** — runs the deterministic, keyword-based
  baseline (`rule_based_baseline.py`). No LLM, no live credentials required.
- **`run_baseline_comparison.py`** — runs the single-agent LLM baseline
  (`baseline_agent.py`): one LLM call per turn, no multi-agent routing, no
  persistent ADK session state, but using the same real Gmail account as
  Oprina so only the "agent architecture" variable changes.
- **`run_oprina_live_comparison.py`** — runs the same 8 prompts against the
  actual deployed Oprina multi-agent system on Vertex AI Agent Engine (root
  agent → Email/Calendar sub-agent), using a real OAuth-connected test
  account, bypassing the mocked-user pytest harness above.

Each script writes its results to a corresponding JSON file in `data/`:
`rule_based_comparison_results.json`, `baseline_comparison_results.json`,
and `oprina_live_comparison_results.json`. These three result files are what
the final report's accuracy (75% / 50% / rule-based) and latency
(7.02s / 1.83s / <0.01s) numbers are computed from.

Usage for the live Oprina run (the other two scripts follow the same
pattern without the OAuth test user requirement):

```bash
source backend/.venv/bin/activate
set -a && source backend/.env && set +a
export OPRINA_LIVE_TEST_USER_ID=<a user_id with connected Gmail OAuth tokens>
python3 -m oprina.eval.run_oprina_live_comparison
``` 