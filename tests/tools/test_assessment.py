"""Tests for the assessment read tools."""

import pytest

from canvas_mcp.tools import assessment

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        assessment.list_quizzes,
        {'course_id': 12},
        '/api/v1/courses/12/quizzes',
        LIST_PAYLOAD,
    ),
    (
        assessment.list_rubrics,
        {'course_id': 12},
        '/api/v1/courses/12/rubrics',
        LIST_PAYLOAD,
    ),
    (
        assessment.list_outcome_groups,
        {'course_id': 12},
        '/api/v1/courses/12/outcome_groups',
        LIST_PAYLOAD,
    ),
    (
        assessment.get_outcome_results,
        {'course_id': 12},
        '/api/v1/courses/12/outcome_results',
        OBJECT_PAYLOAD,
    ),
    (
        assessment.list_custom_gradebook_columns,
        {'course_id': 12},
        '/api/v1/courses/12/custom_gradebook_columns',
        LIST_PAYLOAD,
    ),
    (
        assessment.get_late_policy,
        {'course_id': 12},
        '/api/v1/courses/12/late_policy',
        OBJECT_PAYLOAD,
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
