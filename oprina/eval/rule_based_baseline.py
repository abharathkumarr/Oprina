"""
Rule-based baseline for the Workbook 2 (WB2-6) evaluation.

This is the second, simpler baseline referenced in the Evaluation Methodology
chapter: a deterministic keyword/regex intent matcher with no LLM call at all.
It corresponds to the "rule-based email filtering" class of baseline
identified in Workbook 1, Section 3.1 (e.g. SaneBox: rule-based filtering,
no generative AI).

Unlike oprina/eval/baseline_agent.py (which needs a live Gemini call and
Gmail OAuth credentials), this baseline is pure Python string matching and
can be executed immediately, offline, with no external credentials -
which is why it is the baseline actually run and reported with real numbers
in the Workbook 2 submission, while the single-agent LLM baseline is
reported as implemented-but-pending-live-execution.

Scope note: this baseline evaluates intent-to-tool mapping accuracy only
(does the assistant pick the right Gmail operation and extract the right
arguments from natural language). It does not execute real Gmail API calls,
so it cannot be used to evaluate end-to-end task success - only NLU/tool
selection, which is one legitimate, narrower slice of the same performance
measures used for the other two systems (Oprina, single-agent LLM baseline).
"""

import re
from typing import Any, Dict, Optional


def _extract_max_results(text: str, default: int = 10) -> int:
    match = re.search(r"\b(\d+)\b", text)
    return int(match.group(1)) if match else default


def _extract_send_fields(text: str) -> Dict[str, str]:
    to_match = re.search(r"to\s+([^\s]+@[^\s,]+)", text, re.IGNORECASE)
    subject_match = re.search(r"subject\s+['\"]([^'\"]+)['\"]", text, re.IGNORECASE)
    body_match = re.search(r"body\s+['\"]([^'\"]+)['\"]", text, re.IGNORECASE)
    return {
        "to": to_match.group(1) if to_match else "",
        "subject": subject_match.group(1) if subject_match else "",
        "body": body_match.group(1) if body_match else "",
    }


def _map_time_phrase_to_gmail_query(text: str) -> str:
    text_lower = text.lower()
    if "last week" in text_lower or "past week" in text_lower:
        return "newer_than:7d"
    if "today" in text_lower:
        return "newer_than:1d"
    if "yesterday" in text_lower:
        return "newer_than:2d"
    return ""


def classify_intent(user_message: str) -> Dict[str, Any]:
    """
    Deterministic keyword-based intent classifier over the same 4 Gmail
    operations covered by oprina/eval/data/email_workflows.test.json.

    Returns a record shaped like the LLM-based baseline's output so both
    can be scored with the same comparison harness:
        {"tool_name": str | None, "tool_args": dict}
    """
    text = user_message.strip()
    text_lower = text.lower()

    if "send" in text_lower and "email" in text_lower:
        return {"tool_name": "gmail_send_message", "tool_args": _extract_send_fields(text)}

    if "search" in text_lower:
        query = _map_time_phrase_to_gmail_query(text)
        return {
            "tool_name": "gmail_search_messages",
            "tool_args": {"search_query": query, "max_results": _extract_max_results(text)},
        }

    if "profile" in text_lower:
        return {"tool_name": "gmail_get_profile", "tool_args": {}}

    if "email" in text_lower or "inbox" in text_lower or "message" in text_lower:
        return {
            "tool_name": "gmail_list_messages",
            "tool_args": {"query": "", "max_results": _extract_max_results(text)},
        }

    return {"tool_name": None, "tool_args": {}}
