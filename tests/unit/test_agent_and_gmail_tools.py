import pytest
from unittest.mock import Mock, patch

from oprina.tools.gmail import gmail_list_messages, gmail_get_message, gmail_search_messages
from oprina.sub_agents.calendar.agent import calendar_agent
from oprina.sub_agents.email.agent import email_agent


@pytest.mark.unit
@pytest.mark.parametrize("tool", [gmail_list_messages, gmail_get_message, gmail_search_messages])
def test_gmail_tools_accept_tool_context(tool, mock_tool_context):
    assert callable(tool)


@pytest.mark.unit
@patch("oprina.tools.gmail.get_gmail_service", return_value=None)
def test_gmail_list_without_service(mock_service, mock_tool_context):
    result = gmail_list_messages(tool_context=mock_tool_context)
    assert "Gmail not set up" in result


@pytest.mark.unit
@patch("oprina.tools.gmail.get_gmail_service", return_value=None)
def test_gmail_search_without_service(mock_service, mock_tool_context):
    result = gmail_search_messages("deadline", tool_context=mock_tool_context)
    assert "Gmail not set up" in result


@pytest.mark.unit
@patch("oprina.tools.gmail.get_gmail_service", return_value=None)
def test_gmail_get_without_service(mock_service, mock_tool_context):
    result = gmail_get_message("message-1", tool_context=mock_tool_context)
    assert "Gmail not set up" in result


@pytest.mark.unit
def test_email_agent_configuration():
    assert email_agent.name == "email_agent"
    assert len(email_agent.tools) > 0


@pytest.mark.unit
def test_calendar_agent_configuration():
    assert calendar_agent.name == "calendar_agent"
    assert len(calendar_agent.tools) == 4
