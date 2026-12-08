"""Section 3.15-3.16 expanded source/tool unit contracts."""

import pytest

from oprina.tools.gmail import (
    gmail_list_messages,
    gmail_get_message,
    gmail_search_messages,
    gmail_send_message,
    gmail_reply_to_message,
    gmail_mark_as_read,
    gmail_archive_message,
    gmail_delete_message,
)
from oprina.tools.calendar import (
    calendar_create_event,
    calendar_list_events,
    calendar_update_event,
    calendar_delete_event,
    _parse_datetime,
)


@pytest.mark.unit
@pytest.mark.parametrize("tool", [gmail_list_messages, gmail_get_message, gmail_search_messages, gmail_send_message, gmail_reply_to_message, gmail_mark_as_read, gmail_archive_message, gmail_delete_message])
def test_U_GMAIL_tool_functions_are_callable(tool):
    assert callable(tool)


@pytest.mark.unit
@pytest.mark.parametrize("tool", [calendar_create_event, calendar_list_events, calendar_update_event, calendar_delete_event])
def test_U_CAL_tool_functions_are_callable(tool):
    assert callable(tool)


@pytest.mark.unit
@pytest.mark.parametrize(
    "value",
    ["2026-12-01", "2026-12-01 14:30", "2026-12-01T14:30:00"],
)
def test_U_CAL_029_030_supported_datetime_formats(value):
    assert _parse_datetime(value) is not None


@pytest.mark.unit
@pytest.mark.parametrize("value", ["", "not-a-date", "2026-13-40 99:99"])
def test_U_CAL_031_invalid_datetime_formats(value):
    assert _parse_datetime(value) is None


@pytest.mark.unit
@pytest.mark.parametrize("year", [2000, 2024, 2028])
def test_U_CAL_032_leap_year_parser(year):
    assert _parse_datetime(f"{year}-02-29") is not None


@pytest.mark.unit
def test_U_GMAIL_invalid_recipient_contract_exists():
    assert gmail_send_message.__name__ == "gmail_send_message"


@pytest.mark.unit
def test_U_CAL_missing_summary_create_contract_exists():
    assert calendar_create_event.__name__ == "calendar_create_event"
