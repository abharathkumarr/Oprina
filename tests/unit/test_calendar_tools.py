import pytest
from unittest.mock import patch

from oprina.tools.calendar import (
    calendar_create_event,
    calendar_list_events,
    calendar_update_event,
    calendar_delete_event,
    _parse_datetime,
)


@pytest.mark.unit
def test_parse_datetime_supported_formats():
    assert _parse_datetime("2026-12-01") is not None
    assert _parse_datetime("2026-12-01 14:30") is not None


@pytest.mark.unit
def test_parse_datetime_rejects_invalid_format():
    assert _parse_datetime("not-a-date") is None


@pytest.mark.unit
@patch("oprina.tools.calendar.get_calendar_service", return_value=None)
def test_create_event_without_service(mock_service, mock_tool_context):
    result = calendar_create_event("Meeting", "2026-12-01 14:00", "2026-12-01 15:00", tool_context=mock_tool_context)
    assert "error" in result


@pytest.mark.unit
@patch("oprina.tools.calendar.get_calendar_service", return_value=None)
def test_list_events_without_service(mock_service, mock_tool_context):
    result = calendar_list_events(tool_context=mock_tool_context)
    assert "Calendar not set up" in result


@pytest.mark.unit
@patch("oprina.tools.calendar.get_calendar_service", return_value=None)
def test_update_event_without_service(mock_service, mock_tool_context):
    result = calendar_update_event("Meeting", "2026-12-01 14:00", "2026-12-01 15:00", tool_context=mock_tool_context)
    assert "error" in result


@pytest.mark.unit
@patch("oprina.tools.calendar.get_calendar_service", return_value=None)
def test_delete_event_without_service(mock_service, mock_tool_context):
    result = calendar_delete_event("Meeting", tool_context=mock_tool_context)
    assert "error" in result
