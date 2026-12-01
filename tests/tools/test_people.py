"""Tests for the people read tools."""

import httpx
import pytest

from canvas_mcp.tools import people

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        people.list_course_users,
        {'course_id': 12},
        '/api/v1/courses/12/users',
        LIST_PAYLOAD,
    ),
    (
        people.list_enrollments,
        {'course_id': 12},
        '/api/v1/courses/12/enrollments',
        LIST_PAYLOAD,
    ),
    (
        people.list_sections,
        {'course_id': 12},
        '/api/v1/courses/12/sections',
        LIST_PAYLOAD,
    ),
    (
        people.list_groups,
        {'course_id': 12},
        '/api/v1/courses/12/groups',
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


def test_list_course_users_filters_by_role(use_canvas):
    """The role filter is sent as enrollment_type[]."""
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

    people.list_course_users(12, enrollment_type="teacher")

    assert seen[0].url.params.get_list("enrollment_type[]") == ["teacher"]
