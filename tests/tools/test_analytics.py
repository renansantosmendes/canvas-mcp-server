"""Tests for the analytics read tools."""

import pytest

from canvas_mcp.tools import analytics

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        analytics.get_course_activity,
        {'course_id': 12},
        '/api/v1/courses/12/analytics/activity',
        LIST_PAYLOAD,
    ),
    (
        analytics.get_assignment_analytics,
        {'course_id': 12},
        '/api/v1/courses/12/analytics/assignments',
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
