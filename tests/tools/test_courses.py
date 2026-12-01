import httpx
import pytest

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.tools import courses
from canvas_mcp.tools.courses import get_course, list_courses, summarize_course


def use_client(monkeypatch, handler):
    client = CanvasClient("https://canvas.test", "tok", transport=httpx.MockTransport(handler))
    monkeypatch.setattr(courses, "get_canvas_client", lambda: client)


def test_summarize_course_keeps_the_fields_a_model_needs():
    summary = summarize_course(
        {"id": 1, "name": "AI", "course_code": "X", "term": {"name": "2026/2"}, "workflow_state": "available", "total_students": 49}
    )

    assert summary["term"] == "2026/2"
    assert summary["total_students"] == 49
    assert summary["status"] == "available"


def test_list_courses_asks_for_active_published_courses(monkeypatch):
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json=[{"id": 1, "name": "AI"}])

    use_client(monkeypatch, handler)

    result = list_courses()

    assert result == [summarize_course({"id": 1, "name": "AI"})]
    assert "enrollment_state=active" in str(seen[0].url)
    assert "state%5B%5D=available" in str(seen[0].url) or "state[]=available" in str(seen[0].url)


def test_get_course_returns_a_summary(monkeypatch):
    use_client(monkeypatch, lambda request: httpx.Response(200, json={"id": 7, "name": "Course"}))

    assert get_course(7)["name"] == "Course"


def test_canvas_failure_becomes_an_error_result(monkeypatch):
    use_client(monkeypatch, lambda request: httpx.Response(401, json={"errors": "invalid token"}))

    result = get_course(7)

    assert "error" in result
    assert "HTTP 401" in result["error"]
