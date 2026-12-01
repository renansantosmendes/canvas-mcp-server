"""Tests for the communication read tools."""

import httpx
import pytest

from canvas_mcp.tools import communication

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        communication.list_conversations,
        {},
        '/api/v1/conversations',
        LIST_PAYLOAD,
    ),
    (
        communication.list_calendar_events,
        {'start_date': '2026-12-01'},
        '/api/v1/calendar_events',
        LIST_PAYLOAD,
    ),
    (
        communication.list_planner_items,
        {},
        '/api/v1/planner/items',
        LIST_PAYLOAD,
    ),
]


@pytest.mark.parametrize(
    "tool, arguments, path, payload",
    CASES,
    ids=[case[0].__name__ for case in CASES],
)
def test_read_tool_returns_canvas_data(
    check_read_tool,
    tool,
    arguments,
    path,
    payload,
):
    """Each read tool sends a GET to its endpoint and returns its data."""
    check_read_tool(tool, arguments, path, payload)


def test_list_calendar_events_skips_empty_dates(use_canvas):
    """Empty dates are not sent, so Canvas picks its default range."""
    seen = []

    def handler(request):
        """Record the request and answer with an empty list.

        Parameters
        ----------
        request : httpx.Request
            Request sent by the tool.

        Returns
        -------
        httpx.Response
            Empty successful response.
        """
        seen.append(request)
        return httpx.Response(200, json=[])

    use_canvas(handler)

    communication.list_calendar_events("", "")

    assert "start_date" not in seen[0].url.params
    assert "end_date" not in seen[0].url.params
