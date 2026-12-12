"""
WB2-6 Evaluation Methodology - Oprina (multi-agent) live comparison runner.

Companion to run_baseline_comparison.py. Runs the SAME 8 prompts from
oprina/eval/data/email_workflows.test.json against the real deployed
Vertex AI Agent Engine (root agent -> email sub-agent), using the same
live, OAuth-connected test account as the baseline run, so the two are
a fair apples-to-apples comparison (same user, same Gmail account, same
prompts, same day).

This intentionally bypasses the local ADK AgentEvaluator/pytest harness
(oprina/eval/test_eval.py), because that harness's dataset uses a fake
session user_id ("test_user") with no real OAuth tokens attached - it
would fail on authentication rather than exercise real tool selection.
Talking to the actual deployed agent with a real connected user_id
gives a true "Oprina in production" data point instead.

One session per test case (fresh conversation), matching the baseline's
one-call-per-case design. The final tool actually invoked by the
email/calendar sub-agent (ignoring internal ADK `transfer_to_agent`
routing calls) is compared against the dataset's expected tool_name.

Usage:
    source backend/.venv/bin/activate
    set -a && source backend/.env && set +a
    export OPRINA_LIVE_TEST_USER_ID=<a user_id with connected Gmail OAuth tokens>
    python3 -m oprina.eval.run_oprina_live_comparison
"""

import json
import os
import pathlib
import sys
import time

import vertexai
from vertexai import agent_engines

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

DATA_FILE = pathlib.Path(__file__).parent / "data" / "email_workflows.test.json"
RESULTS_FILE = pathlib.Path(__file__).parent / "data" / "oprina_live_comparison_results.json"


def _expected_tool_use(eval_case: dict) -> dict:
    conversation = eval_case.get("conversation", [])
    if not conversation:
        return {}
    tool_uses = conversation[0].get("intermediate_data", {}).get("tool_uses", [])
    return tool_uses[0] if tool_uses else {}


def _user_prompt(eval_case: dict) -> str:
    conversation = eval_case.get("conversation", [])
    if not conversation:
        return ""
    parts = conversation[0].get("user_content", {}).get("parts", [])
    return parts[0].get("text", "") if parts else ""


def _extract_tool_call_and_text(events: list) -> dict:
    """Pull the last substantive tool call (skipping ADK's internal
    transfer_to_agent routing) and the final natural-language text."""
    tool_name = None
    tool_args = {}
    final_text = None

    for event in events:
        parts = event.get("content", {}).get("parts", [])
        for part in parts:
            fc = part.get("function_call")
            if fc and fc.get("name") != "transfer_to_agent":
                tool_name = fc.get("name")
                tool_args = dict(fc.get("args") or {})
            if "text" in part and part["text"]:
                final_text = part["text"]

    return {"tool_name": tool_name, "tool_args": tool_args, "final_response_text": final_text}


def main() -> None:
    user_id = os.getenv("OPRINA_LIVE_TEST_USER_ID")
    agent_id = os.getenv("VERTEX_AI_AGENT_ID")

    if not user_id or not agent_id:
        print(
            "OPRINA_LIVE_TEST_USER_ID and VERTEX_AI_AGENT_ID must both be set. "
            "This script requires a real deployed agent and a real user_id with "
            "connected Gmail OAuth tokens - see module docstring. Exiting without "
            "fabricating results."
        )
        return

    vertexai.init(
        project=os.getenv("GOOGLE_CLOUD_PROJECT"),
        location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
    )
    app = agent_engines.get(agent_id)

    with open(DATA_FILE) as f:
        dataset = json.load(f)

    eval_cases = dataset.get("eval_cases", [])
    results = []
    correct_tool = 0

    for case in eval_cases:
        prompt = _user_prompt(case)
        expected = _expected_tool_use(case)
        expected_name = expected.get("name")

        start = time.time()
        session = app.create_session(user_id=user_id)
        events = list(app.stream_query(user_id=user_id, session_id=session["id"], message=prompt))
        latency = time.time() - start

        outcome = _extract_tool_call_and_text(events)
        tool_match = outcome["tool_name"] == expected_name
        if tool_match:
            correct_tool += 1

        results.append({
            "eval_id": case.get("eval_id"),
            "prompt": prompt,
            "expected_tool": expected_name,
            "expected_args": expected.get("args", {}),
            "oprina_tool": outcome["tool_name"],
            "oprina_args": outcome["tool_args"],
            "oprina_final_response": outcome["final_response_text"],
            "tool_match": tool_match,
            "latency_seconds": latency,
        })

        print(f"[{case.get('eval_id')}] expected={expected_name} got={outcome['tool_name']} "
              f"match={tool_match} ({latency:.1f}s)")

    summary = {
        "total_cases": len(eval_cases),
        "tool_selection_accuracy": correct_tool / len(eval_cases) if eval_cases else 0.0,
        "results": results,
    }

    with open(RESULTS_FILE, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\nRan {len(eval_cases)} cases. Tool-selection accuracy: {summary['tool_selection_accuracy']:.0%}")
    print(f"Full results written to {RESULTS_FILE}")


if __name__ == "__main__":
    main()
