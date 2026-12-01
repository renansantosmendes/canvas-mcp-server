"""Tests for the course tools."""

import httpx

from canvas_mcp.tools.courses import (
    get_course,
    list_courses,
    summarize_course,
)


def test_summarize_course_keeps_the_fields_a_model_needs():
    """The summary exposes term, status and number of students."""
    summary = summarize_course(
        {
            "id": 1,
            "name": "AI",
            "course_code": "X",
            "term": {"name": "2026/2"},
            "workflow_state": "available",
            "total_students": 49,
        }
    )

    assert summary["term"] == "2026/2"
    assert summary["total_students"] == 49
    assert summary["status"] == "available"


def test_list_courses_asks_for_active_published_courses(use_canvas):
    """The request filters by active enrollment and published state."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json=[{"id": 1, "name": "AI"}])

    use_canvas(handler)

    result = list_courses()

    assert result["items"] == [summarize_course({"id": 1, "name": "AI"})]
    assert result["total"] == 1
    assert seen[0].url.params.get("enrollment_state") == "active"
    assert seen[0].url.params.get_list("state[]") == ["available"]


def test_get_course_returns_a_summary(use_canvas):
    """The course is read and summarized."""
    use_canvas(
        lambda request: httpx.Response(200, json={"id": 7, "name": "Course"})
    )

    assert get_course(7)["name"] == "Course"


def test_canvas_failure_becomes_an_error_result(use_canvas):
    """A Canvas error is returned as a readable error, not raised."""
    use_canvas(
        lambda request: httpx.Response(401, json={"errors": "invalid token"})
    )

    result = get_course(7)

    assert "error" in result
    assert "HTTP 401" in result["error"]
