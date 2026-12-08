"""Section 3.17-3.18 unit tests for shared utilities and cross-agent workflows."""

from datetime import datetime

import pytest

from oprina.common.utils import (
    format_timestamp,
    safe_get_nested_value,
    truncate_string,
    extract_user_info_from_session,
    validate_tool_context,
    get_user_preferences,
    start_workflow,
    update_workflow,
    get_workflow_data,
    pass_data_between_agents,
)


@pytest.mark.unit
def test_U_COMMON_001_format_timestamp():
    timestamp = format_timestamp(datetime(2026, 11, 30, 12, 0, 0))
    assert timestamp.startswith("2026-11-30")


@pytest.mark.unit
def test_U_COMMON_002_003_nested_lookup():
    data = {"a": {"b": {"c": 3}}}
    assert safe_get_nested_value(data, ["a", "b", "c"]) == 3
    assert safe_get_nested_value(data, ["missing"], "fallback") == "fallback"


@pytest.mark.unit
def test_U_COMMON_004_005_truncate_string():
    assert truncate_string("short", 100) == "short"
    assert truncate_string("abcdefghijk", 8) == "abcde..."


@pytest.mark.unit
def test_U_COMMON_006_extract_user_info(mock_tool_context):
    mock_tool_context.state["user:id"] = "user-1"
    mock_tool_context.state["user:name"] = "Test User"
    mock_tool_context.state["user:email"] = "test@example.com"
    info = extract_user_info_from_session(mock_tool_context)
    assert info["user_id"] == "user-1"
    assert info["user_name"] == "Test User"
    assert info["user_email"] == "test@example.com"


@pytest.mark.unit
def test_U_COMMON_007_008_validate_context(mock_tool_context):
    assert validate_tool_context(mock_tool_context, "test") is True
    assert validate_tool_context(None, "test") is True


@pytest.mark.unit
def test_U_COMMON_010_012_preferences(mock_tool_context):
    assert get_user_preferences(mock_tool_context, {"tone": "brief"}) == {"tone": "brief"}


@pytest.mark.unit
def test_U_COMMON_013_016_workflow_lifecycle(mock_tool_context):
    workflow_id = start_workflow(mock_tool_context, "meeting", {"total_steps": 2, "data": "fake"})
    assert workflow_id.startswith("workflow_meeting_")
    assert update_workflow(mock_tool_context, workflow_id, {"step": 1}) is True
    workflow = get_workflow_data(mock_tool_context, workflow_id)
    assert workflow["status"] == "started"
    assert update_workflow(mock_tool_context, workflow_id, {"step": 2}) is True
    workflow = get_workflow_data(mock_tool_context, workflow_id)
    assert workflow["status"] == "completed"


@pytest.mark.unit
def test_U_COMMON_015_missing_workflow(mock_tool_context):
    assert update_workflow(mock_tool_context, "workflow-missing", {"step": 1}) is False
    assert get_workflow_data(mock_tool_context, "workflow-missing") is None


@pytest.mark.unit
def test_U_COMMON_017_cross_agent_transfer(mock_tool_context):
    assert pass_data_between_agents(mock_tool_context, "email_agent", "calendar_agent", {"deadline": "2026-12-01"}, "handoff") is True
    assert mock_tool_context.state["transfer:email_agent_to_calendar_agent"]["operation"] == "handoff"
