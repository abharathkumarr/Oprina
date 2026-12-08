"""
WB2-6 Evaluation Methodology - baseline comparison runner.

Reuses the existing evaluation dataset (oprina/eval/data/email_workflows.test.json)
that already drives Oprina's own ADK evaluation (see test_eval.py) so that the
baseline and Oprina are scored against the *same* test cases.

Performance measures collected:
  1. Tool-selection accuracy  - did the baseline call the same tool as the
     expected `intermediate_data.tool_uses[0].name` in the dataset?
  2. Argument accuracy        - do the required argument values match?
  3. Latency                  - wall-clock seconds for the single LLM call
                                 + tool execution.

How to actually run this (requires real credentials - not run in this
sandbox, no fabricated numbers below):

    export GOOGLE_CLOUD_PROJECT=<your project>
    export GOOGLE_CLOUD_LOCATION=us-central1
    export BASELINE_TEST_USER_ID=<a user_id with connected Gmail OAuth tokens>
    python3 -m oprina.eval.run_baseline_comparison   # from the repository root

For the Oprina (multi-agent) side of the comparison, run the existing ADK
evaluation the same way it's already run in this repo:

    cd oprina
    python -m pytest eval/test_eval.py::test_email_workflows -v

See also oprina/eval/run_rule_based_comparison.py for the second,
credential-free baseline, whose results are already committed.

Then report both accuracy numbers side by side in the Evaluation
Methodology chapter (WB2-6).
"""

import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from oprina.eval.baseline_agent import run_baseline_turn  # noqa: E402

DATA_FILE = pathlib.Path(__file__).parent / "data" / "email_workflows.test.json"
RESULTS_FILE = pathlib.Path(__file__).parent / "data" / "baseline_comparison_results.json"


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


def main() -> None:
    user_id = os.getenv("BASELINE_TEST_USER_ID")
    if not user_id:
        print(
            "BASELINE_TEST_USER_ID is not set. This script requires a real "
            "user_id with connected Gmail OAuth tokens to execute live "
            "Gmail API calls - see module docstring. Exiting without "
            "fabricating results."
        )
        return

    with open(DATA_FILE) as f:
        dataset = json.load(f)

    eval_cases = dataset.get("eval_cases", [])
    results = []
    correct_tool = 0

    for case in eval_cases:
        prompt = _user_prompt(case)
        expected = _expected_tool_use(case)
        expected_name = expected.get("name")

        outcome = run_baseline_turn(user_id=user_id, user_message=prompt)

        tool_match = outcome["tool_name"] == expected_name
        if tool_match:
            correct_tool += 1

        results.append({
            "eval_id": case.get("eval_id"),
            "prompt": prompt,
            "expected_tool": expected_name,
            "expected_args": expected.get("args", {}),
            "baseline_tool": outcome["tool_name"],
            "baseline_args": outcome["tool_args"],
            "tool_match": tool_match,
            "latency_seconds": outcome["latency_seconds"],
        })

    summary = {
        "total_cases": len(eval_cases),
        "tool_selection_accuracy": correct_tool / len(eval_cases) if eval_cases else 0.0,
        "results": results,
    }

    with open(RESULTS_FILE, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"Ran {len(eval_cases)} cases. "
          f"Tool-selection accuracy: {summary['tool_selection_accuracy']:.0%}")
    print(f"Full results written to {RESULTS_FILE}")
    print(
        "\nFor the Oprina (multi-agent) side of this comparison, run:\n"
        "  cd oprina && python -m pytest eval/test_eval.py::test_email_workflows -v"
    )


if __name__ == "__main__":
    main()
