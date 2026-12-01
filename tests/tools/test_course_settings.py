"""Tests for the course_settings read tools."""

import pytest

from canvas_mcp.tools import course_settings

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        course_settings.list_course_tabs,
        {'course_id': 12},
        '/api/v1/courses/12/tabs',
        LIST_PAYLOAD,
    ),
    (
        course_settings.get_course_settings,
        {'course_id': 12},
        '/api/v1/courses/12/settings',
        OBJECT_PAYLOAD,
    ),
    (
        course_settings.list_course_features,
        {'course_id': 12},
        '/api/v1/courses/12/features',
        LIST_PAYLOAD,
    ),
    (
        course_settings.list_external_tools,
        {'course_id': 12},
        '/api/v1/courses/12/external_tools',
        LIST_PAYLOAD,
    ),
    (
        course_settings.list_content_migrations,
        {'course_id': 12},
        '/api/v1/courses/12/content_migrations',
        LIST_PAYLOAD,
    ),
    (
        course_settings.list_collaborations,
        {'course_id': 12},
        '/api/v1/courses/12/collaborations',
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
