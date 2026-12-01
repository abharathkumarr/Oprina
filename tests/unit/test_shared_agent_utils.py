import pytest

from oprina.common.utils import (
    format_timestamp,
    safe_get_nested_value,
    truncate_string,
    validate_tool_context,
    update_agent_activity,
    get_user_preferences,
    update_user_preferences,
    start_workflow,
    update_workflow,
    get_workflow_data,
    pass_data_between_agents,
)


@pytest.mark.unit
def test_format_timestamp_is_iso():
    value = format_timestamp()
    assert "T" in value


@pytest.mark.unit
def test_safe_nested_lookup():
    data = {"a": {"b": {"c": 42}}}
    assert safe_get_nested_value(data, ["a", "b", "c"]) == 42
    assert safe_get_nested_value(data, ["a", "missing"], "fallback") == "fallback"
    assert safe_get_nested_value(None, ["a"], "fallback") == "fallback"


@pytest.mark.unit
def test_truncate_string():
    assert truncate_string("short", 10) == "short"
    assert truncate_string("abcdefghij", 5) == "ab..."


@pytest.mark.unit
def test_tool_context_missing_is_lenient(mock_tool_context):
    assert validate_tool_context(None, "unit") is True
    assert validate_tool_context(mock_tool_context, "unit") is True


@pytest.mark.unit
def test_agent_activity_updates_state(mock_tool_context):
    assert update_agent_activity(mock_tool_context, "email_agent", "listing_messages")
    assert mock_tool_context.state["last_agent_used"] == "email_agent"
    assert mock_tool_context.state["email:last_activity"] == "listing_messages"


@pytest.mark.unit
def test_user_preferences_defaults_and_updates(mock_tool_context):
    assert get_user_preferences(mock_tool_context, {"tone": "brief"}) == {"tone": "brief"}
    assert update_user_preferences(mock_tool_context, {"tone": "formal", "timezone": "UTC"})
    assert get_user_preferences(mock_tool_context) == {"tone": "formal", "timezone": "UTC"}


@pytest.mark.unit
def test_workflow_lifecycle(mock_tool_context):
    workflow_id = start_workflow(mock_tool_context, "meeting_coordination", {"total_steps": 2})
    assert workflow_id.startswith("workflow_meeting_coordination_")
    assert update_workflow(mock_tool_context, workflow_id, {"step": "availability_checked"})
    data = get_workflow_data(mock_tool_context, workflow_id)
    assert data["status"] == "started"
    assert update_workflow(mock_tool_context, workflow_id, {"step": "event_created"})
    data = get_workflow_data(mock_tool_context, workflow_id)
    assert data["status"] == "completed"


@pytest.mark.unit
def test_missing_workflow_update_is_false(mock_tool_context):
    assert update_workflow(mock_tool_context, "workflow_missing", {"step": 1}) is False


@pytest.mark.unit
def test_cross_agent_data_transfer(mock_tool_context):
    assert pass_data_between_agents(
        mock_tool_context,
        "email_agent",
        "calendar_agent",
        {"deadline": "2026-12-01"},
        "handoff",
    )
    key = "transfer:email_agent_to_calendar_agent"
    assert mock_tool_context.state[key]["data"]["deadline"] == "2026-12-01"
