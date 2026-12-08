"""
Single-agent LLM baseline for the Workbook 2 (WB2-6) evaluation.

This is the more sophisticated of the two baselines compared against Oprina
(see also oprina/eval/rule_based_baseline.py for the deterministic baseline).

Design of the baseline (what makes it a fair, meaningfully different
comparison, not just a copy of Oprina):
  - Single LLM call per user turn (no root-agent routing, no ADK
    sub-agent handoff, no chain-of-thought re-planning across agents).
  - No persistent ADK session state (oprina/common/session_keys.py) -
    each turn is stateless.
  - No voice pipeline, no avatar - text in, text out only.
  - Still uses the same underlying Gmail API access path
    (oprina.tools.auth_utils.get_gmail_service) so the comparison
    isolates "agent architecture" as the variable, not "which Gmail
    client library is used."

This mirrors the baseline category identified in Workbook 1, Section
3.1 ("Email Management Baselines") - specifically the class of
single-shot LLM assistants without multi-agent orchestration or
OAuth-connected multi-step workflows (e.g. Google Gemini for
Workspace, Microsoft Copilot for Outlook).

Function-calling implementation follows the documented google-genai SDK
pattern (manual declaration + manual invocation), verified against
https://ai.google.dev/gemini-api/docs/generate-content/function-calling
and https://googleapis.github.io/python-genai/ (accessed July 2026):
  - types.FunctionDeclaration(..., parameters_json_schema={...})
  - types.Tool(function_declarations=[...])
  - response.function_calls (not manual candidate/part walking)
  - a second generate_content call with types.Part.from_function_response(...)
    to get the final natural-language reply, matching how a real user-facing
    turn would complete.
"""

import os
import time
from typing import Any, Dict, Optional

from google import genai
from google.genai import types as genai_types

from oprina.tools.auth_utils import get_gmail_service


# ---------------------------------------------------------------------------
# Minimal, session-state-free Gmail operations (baseline tool layer)
# ---------------------------------------------------------------------------

def baseline_list_messages(user_id: str, query: str = "", max_results: int = 10) -> Dict[str, Any]:
    """List Gmail messages. No session state, no ADK tool_context."""
    service = get_gmail_service(user_id=user_id)
    if not service:
        return {"error": "Gmail not connected for this user."}

    result = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    messages = result.get("messages", [])

    summaries = []
    for msg in messages[:max_results]:
        msg_data = service.users().messages().get(userId="me", id=msg["id"], format="metadata").execute()
        headers = {h["name"]: h["value"] for h in msg_data.get("payload", {}).get("headers", [])}
        summaries.append({
            "id": msg["id"],
            "from": headers.get("From", "Unknown"),
            "subject": headers.get("Subject", "No Subject"),
        })
    return {"messages": summaries, "count": len(summaries)}


def baseline_search_messages(user_id: str, search_query: str, max_results: int = 10) -> Dict[str, Any]:
    """Search Gmail messages. No session state, no ADK tool_context."""
    return baseline_list_messages(user_id=user_id, query=search_query, max_results=max_results)


def baseline_send_message(user_id: str, to: str, subject: str, body: str) -> Dict[str, Any]:
    """Send a Gmail message. No session state, no ADK tool_context."""
    import base64
    from email.mime.text import MIMEText

    service = get_gmail_service(user_id=user_id)
    if not service:
        return {"error": "Gmail not connected for this user."}

    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

    sent = service.users().messages().send(userId="me", body={"raw": raw}).execute()
    return {"status": "sent", "message_id": sent.get("id"), "to": to, "subject": subject}


def baseline_get_profile(user_id: str) -> Dict[str, Any]:
    """Get Gmail profile. No session state, no ADK tool_context."""
    service = get_gmail_service(user_id=user_id)
    if not service:
        return {"error": "Gmail not connected for this user."}

    return service.users().getProfile(userId="me").execute()


_BASELINE_TOOLS = {
    "baseline_list_messages": baseline_list_messages,
    "baseline_search_messages": baseline_search_messages,
    "baseline_send_message": baseline_send_message,
    "baseline_get_profile": baseline_get_profile,
}

_FUNCTION_DECLARATIONS = [
    genai_types.FunctionDeclaration(
        name="baseline_list_messages",
        description="List the user's most recent Gmail messages.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Optional Gmail search filter."},
                "max_results": {"type": "integer", "description": "Max messages to return."},
            },
        },
    ),
    genai_types.FunctionDeclaration(
        name="baseline_search_messages",
        description="Search Gmail messages using a Gmail search query string.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "search_query": {"type": "string", "description": "Gmail search syntax, e.g. 'newer_than:7d'."},
                "max_results": {"type": "integer", "description": "Max messages to return."},
            },
            "required": ["search_query"],
        },
    ),
    genai_types.FunctionDeclaration(
        name="baseline_send_message",
        description="Send a new Gmail message.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "to": {"type": "string"},
                "subject": {"type": "string"},
                "body": {"type": "string"},
            },
            "required": ["to", "subject", "body"],
        },
    ),
    genai_types.FunctionDeclaration(
        name="baseline_get_profile",
        description="Get the user's Gmail account profile information.",
        parameters_json_schema={"type": "object", "properties": {}},
    ),
]


def run_baseline_turn(user_id: str, user_message: str) -> Dict[str, Any]:
    """
    Execute one stateless, single-LLM-call turn of the baseline assistant.

    Returns a record suitable for direct comparison against Oprina's
    ADK eval output format (intermediate_data.tool_uses in
    oprina/eval/data/*.test.json):
        {
          "tool_name": str | None,
          "tool_args": dict,
          "tool_result": Any,
          "final_response_text": str | None,
          "latency_seconds": float,
        }
    """
    start = time.time()

    client = genai.Client(
        vertexai=True,
        project=os.getenv("GOOGLE_CLOUD_PROJECT"),
        location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
    )

    tool = genai_types.Tool(function_declarations=_FUNCTION_DECLARATIONS)
    config = genai_types.GenerateContentConfig(tools=[tool])
    model = "gemini-2.5-flash"  # matches the model used throughout oprina/ (see agent.py, sub_agents/*)

    response = client.models.generate_content(model=model, contents=user_message, config=config)

    if not response.function_calls:
        latency = time.time() - start
        return {
            "tool_name": None,
            "tool_args": {},
            "tool_result": None,
            "final_response_text": response.text,
            "latency_seconds": latency,
        }

    function_call = response.function_calls[0]
    tool_name = function_call.name
    tool_args = dict(function_call.args) if function_call.args else {}
    tool_args_with_user = {**tool_args, "user_id": user_id}

    tool_fn = _BASELINE_TOOLS.get(tool_name)
    tool_result: Optional[Any] = None
    if tool_fn:
        try:
            tool_result = tool_fn(**tool_args_with_user)
        except Exception as exc:  # pragma: no cover - surfaced in comparison output
            tool_result = {"error": str(exc)}

    # Second turn: send the function result back so the model can produce
    # the final natural-language reply a real user would see.
    final_text: Optional[str] = None
    try:
        function_response_part = genai_types.Part.from_function_response(
            name=tool_name,
            response={"result": tool_result},
        )
        history = [
            genai_types.Content(role="user", parts=[genai_types.Part(text=user_message)]),
            response.candidates[0].content,
            genai_types.Content(role="user", parts=[function_response_part]),
        ]
        final_response = client.models.generate_content(model=model, contents=history, config=config)
        final_text = final_response.text
    except Exception:  # pragma: no cover - final reply is best-effort for qualitative comparison
        final_text = None

    latency = time.time() - start

    return {
        "tool_name": tool_name,
        "tool_args": tool_args,
        "tool_result": tool_result,
        "final_response_text": final_text,
        "latency_seconds": latency,
    }
