"""Tests for the assignments read tools."""

import pytest

from canvas_mcp.tools import assignments

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        assignments.list_assignments,
        {'course_id': 12},
        '/api/v1/courses/12/assignments',
        LIST_PAYLOAD,
    ),
    (
        assignments.list_assignment_groups,
        {'course_id': 12},
        '/api/v1/courses/12/assignment_groups',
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
