"""
Executes the rule-based baseline (oprina/eval/rule_based_baseline.py) against
the real Workbook 2 evaluation dataset (oprina/eval/data/email_workflows.test.json)
and writes real, reproducible results - no live credentials required.

Run (from the repository root):
    python3 -m oprina.eval.run_rule_based_comparison

This baseline has no external dependencies beyond the Python standard
library, so - unlike run_baseline_comparison.py - it was actually executed
during preparation of this Workbook, and its output committed to
oprina/eval/data/rule_based_comparison_results.json.
"""

import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from oprina.eval.rule_based_baseline import classify_intent  # noqa: E402

DATA_FILE = pathlib.Path(__file__).parent / "data" / "email_workflows.test.json"
RESULTS_FILE = pathlib.Path(__file__).parent / "data" / "rule_based_comparison_results.json"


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


def _args_match(expected: dict, actual: dict) -> bool:
    if not expected:
        return not actual
    for key in ("to", "subject", "search_query"):
        if key in expected and expected[key] != actual.get(key):
            return False
    return True


def main() -> None:
    with open(DATA_FILE) as f:
        dataset = json.load(f)

    eval_cases = dataset.get("eval_cases", [])
    results = []
    correct_tool = 0
    correct_args = 0

    for case in eval_cases:
        prompt = _user_prompt(case)
        expected = _expected_tool_use(case)
        expected_name = expected.get("name")
        expected_args = expected.get("args", {})

        start = time.time()
        outcome = classify_intent(prompt)
        latency = time.time() - start

        tool_match = outcome["tool_name"] == expected_name
        args_match = _args_match(expected_args, outcome["tool_args"]) if tool_match else False

        if tool_match:
            correct_tool += 1
        if args_match:
            correct_args += 1

        results.append({
            "eval_id": case.get("eval_id"),
            "prompt": prompt,
            "expected_tool": expected_name,
            "expected_args": expected_args,
            "baseline_tool": outcome["tool_name"],
            "baseline_args": outcome["tool_args"],
            "tool_match": tool_match,
            "args_match": args_match,
            "latency_seconds": round(latency, 6),
        })

    total = len(eval_cases)
    summary = {
        "baseline": "rule_based (deterministic keyword matcher, no LLM)",
        "total_cases": total,
        "tool_selection_accuracy": correct_tool / total if total else 0.0,
        "argument_accuracy": correct_args / total if total else 0.0,
        "results": results,
    }

    with open(RESULTS_FILE, "w") as f:
        json.dump(summary, f, indent=2)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
