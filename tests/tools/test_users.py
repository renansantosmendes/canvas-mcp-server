"""Tests for the users read tools."""

import pytest

from canvas_mcp.tools import users

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        users.get_my_account,
        {},
        '/api/v1/users/self',
        OBJECT_PAYLOAD,
    ),
    (
        users.get_my_profile,
        {},
        '/api/v1/users/self/profile',
        OBJECT_PAYLOAD,
    ),
    (
        users.list_my_courses,
        {},
        '/api/v1/users/self/courses',
        LIST_PAYLOAD,
    ),
    (
        users.list_my_favorite_courses,
        {},
        '/api/v1/users/self/favorites/courses',
        LIST_PAYLOAD,
    ),
    (
        users.list_my_todo_items,
        {},
        '/api/v1/users/self/todo',
        LIST_PAYLOAD,
    ),
    (
        users.list_my_upcoming_events,
        {},
        '/api/v1/users/self/upcoming_events',
        LIST_PAYLOAD,
    ),
    (
        users.list_my_missing_submissions,
        {},
        '/api/v1/users/self/missing_submissions',
        LIST_PAYLOAD,
    ),
    (
        users.list_my_activity_stream,
        {},
        '/api/v1/users/self/activity_stream',
        LIST_PAYLOAD,
    ),
    (
        users.list_my_files,
        {},
        '/api/v1/users/self/files',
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
