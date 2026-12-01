"""Tests for the content read tools."""

import pytest

from canvas_mcp.tools import content

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        content.list_pages,
        {'course_id': 12},
        '/api/v1/courses/12/pages',
        LIST_PAYLOAD,
    ),
    (
        content.list_course_files,
        {'course_id': 12},
        '/api/v1/courses/12/files',
        LIST_PAYLOAD,
    ),
    (
        content.list_discussion_topics,
        {'course_id': 12},
        '/api/v1/courses/12/discussion_topics',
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
