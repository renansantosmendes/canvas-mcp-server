"""Tests for every read tool: path, method and returned data."""

import httpx
import pytest

from canvas_mcp.tools import (
    accounts,
    analytics,
    assessment,
    assignments,
    communication,
    content,
    course_settings,
    people,
    users,
)

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (users.get_my_account, {}, "/api/v1/users/self", OBJECT_PAYLOAD),
    (users.get_my_profile, {}, "/api/v1/users/self/profile", OBJECT_PAYLOAD),
    (users.list_my_courses, {}, "/api/v1/users/self/courses", LIST_PAYLOAD),
    (
        users.list_my_favorite_courses,
        {},
        "/api/v1/users/self/favorites/courses",
        LIST_PAYLOAD,
    ),
    (users.list_my_todo_items, {}, "/api/v1/users/self/todo", LIST_PAYLOAD),
    (
        users.list_my_upcoming_events,
        {},
        "/api/v1/users/self/upcoming_events",
        LIST_PAYLOAD,
    ),
    (
        users.list_my_missing_submissions,
        {},
        "/api/v1/users/self/missing_submissions",
        LIST_PAYLOAD,
    ),
    (
        users.list_my_activity_stream,
        {},
        "/api/v1/users/self/activity_stream",
        LIST_PAYLOAD,
    ),
    (users.list_my_files, {}, "/api/v1/users/self/files", LIST_PAYLOAD),
    (
        people.list_course_users,
        {"course_id": 12},
        "/api/v1/courses/12/users",
        LIST_PAYLOAD,
    ),
    (
        people.list_enrollments,
        {"course_id": 12},
        "/api/v1/courses/12/enrollments",
        LIST_PAYLOAD,
    ),
    (
        people.list_sections,
        {"course_id": 12},
        "/api/v1/courses/12/sections",
        LIST_PAYLOAD,
    ),
    (
        people.list_groups,
        {"course_id": 12},
        "/api/v1/courses/12/groups",
        LIST_PAYLOAD,
    ),
    (
        assignments.list_assignments,
        {"course_id": 12},
        "/api/v1/courses/12/assignments",
        LIST_PAYLOAD,
    ),
    (
        assignments.list_assignment_groups,
        {"course_id": 12},
        "/api/v1/courses/12/assignment_groups",
        LIST_PAYLOAD,
    ),
    (
        content.list_pages,
        {"course_id": 12},
        "/api/v1/courses/12/pages",
        LIST_PAYLOAD,
    ),
    (
        content.list_course_files,
        {"course_id": 12},
        "/api/v1/courses/12/files",
        LIST_PAYLOAD,
    ),
    (
        content.list_discussion_topics,
        {"course_id": 12},
        "/api/v1/courses/12/discussion_topics",
        LIST_PAYLOAD,
    ),
    (
        assessment.list_quizzes,
        {"course_id": 12},
        "/api/v1/courses/12/quizzes",
        LIST_PAYLOAD,
    ),
    (
        assessment.list_rubrics,
        {"course_id": 12},
        "/api/v1/courses/12/rubrics",
        LIST_PAYLOAD,
    ),
    (
        assessment.list_outcome_groups,
        {"course_id": 12},
        "/api/v1/courses/12/outcome_groups",
        LIST_PAYLOAD,
    ),
    (
        assessment.get_outcome_results,
        {"course_id": 12},
        "/api/v1/courses/12/outcome_results",
        OBJECT_PAYLOAD,
    ),
    (
        assessment.list_custom_gradebook_columns,
        {"course_id": 12},
        "/api/v1/courses/12/custom_gradebook_columns",
        LIST_PAYLOAD,
    ),
    (
        assessment.get_late_policy,
        {"course_id": 12},
        "/api/v1/courses/12/late_policy",
        OBJECT_PAYLOAD,
    ),
    (
        course_settings.list_course_tabs,
        {"course_id": 12},
        "/api/v1/courses/12/tabs",
        LIST_PAYLOAD,
    ),
    (
        course_settings.get_course_settings,
        {"course_id": 12},
        "/api/v1/courses/12/settings",
        OBJECT_PAYLOAD,
    ),
    (
        course_settings.list_course_features,
        {"course_id": 12},
        "/api/v1/courses/12/features",
        LIST_PAYLOAD,
    ),
    (
        course_settings.list_external_tools,
        {"course_id": 12},
        "/api/v1/courses/12/external_tools",
        LIST_PAYLOAD,
    ),
    (
        course_settings.list_content_migrations,
        {"course_id": 12},
        "/api/v1/courses/12/content_migrations",
        LIST_PAYLOAD,
    ),
    (
        course_settings.list_collaborations,
        {"course_id": 12},
        "/api/v1/courses/12/collaborations",
        LIST_PAYLOAD,
    ),
    (
        analytics.get_course_activity,
        {"course_id": 12},
        "/api/v1/courses/12/analytics/activity",
        LIST_PAYLOAD,
    ),
    (
        analytics.get_assignment_analytics,
        {"course_id": 12},
        "/api/v1/courses/12/analytics/assignments",
        LIST_PAYLOAD,
    ),
    (
        communication.list_conversations,
        {},
        "/api/v1/conversations",
        LIST_PAYLOAD,
    ),
    (
        communication.list_calendar_events,
        {"start_date": "2026-12-01"},
        "/api/v1/calendar_events",
        LIST_PAYLOAD,
    ),
    (
        communication.list_planner_items,
        {},
        "/api/v1/planner/items",
        LIST_PAYLOAD,
    ),
    (accounts.list_terms, {}, "/api/v1/accounts/1/terms", OBJECT_PAYLOAD),
    (
        accounts.list_account_outcome_groups,
        {"account_id": 2},
        "/api/v1/accounts/2/outcome_groups",
        LIST_PAYLOAD,
    ),
]


@pytest.mark.parametrize(
    "tool, arguments, path, payload",
    CASES,
    ids=[case[0].__name__ for case in CASES],
)
def test_read_tool_calls_the_endpoint_and_returns_canvas_data(
    use_canvas,
    tool,
    arguments,
    path,
    payload,
):
    """Each read tool sends a GET to its endpoint and returns its data."""
    seen = []

    def handler(request):
        """Record the request and answer with the expected payload.

        Parameters
        ----------
        request : httpx.Request
            Request sent by the tool.

        Returns
        -------
        httpx.Response
            Successful response with the expected payload.
        """
        seen.append(request)
        return httpx.Response(200, json=payload)

    use_canvas(handler)

    result = tool(**arguments)

    assert result == payload
    assert seen[0].method == "GET"
    assert seen[0].url.path == path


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
