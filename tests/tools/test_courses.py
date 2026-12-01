"""Tests for the course tools."""

import httpx

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.tools import courses
from canvas_mcp.tools.courses import get_course, list_courses, summarize_course


def use_client(monkeypatch, handler):
    """Point the course tools to a client with a mocked transport.

    Parameters
    ----------
    monkeypatch : pytest.MonkeyPatch
        Fixture used to replace the shared client.
    handler : Callable[[httpx.Request], httpx.Response]
        Function that answers each request.
    """
    client = CanvasClient(
        "https://canvas.test",
        "tok",
        transport=httpx.MockTransport(handler),
    )
    monkeypatch.setattr(courses, "get_canvas_client", lambda: client)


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


def test_list_courses_asks_for_active_published_courses(monkeypatch):
    """The request filters by active enrollment and published state."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json=[{"id": 1, "name": "AI"}])

    use_client(monkeypatch, handler)

    result = list_courses()

    assert result == [summarize_course({"id": 1, "name": "AI"})]
    assert seen[0].url.params.get("enrollment_state") == "active"
    assert seen[0].url.params.get_list("state[]") == ["available"]


def test_get_course_returns_a_summary(monkeypatch):
    """The course is read and summarized."""
    use_client(
        monkeypatch,
        lambda request: httpx.Response(200, json={"id": 7, "name": "Course"}),
    )

    assert get_course(7)["name"] == "Course"


def test_canvas_failure_becomes_an_error_result(monkeypatch):
    """A Canvas error is returned as a readable error, not raised."""
    use_client(
        monkeypatch,
        lambda request: httpx.Response(401, json={"errors": "invalid token"}),
    )

    result = get_course(7)

    assert "error" in result
    assert "HTTP 401" in result["error"]
