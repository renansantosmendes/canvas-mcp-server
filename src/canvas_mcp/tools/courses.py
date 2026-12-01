"""Tools that read the courses of the Canvas account."""

from typing import Any

from canvas_mcp.tools.common import (
    fetch_list,
    fetch_object,
    report_failures,
    paginated,
)

COURSE_INCLUDES = ["term", "total_students"]


def summarize_course(course: dict[str, Any]) -> dict[str, Any]:
    """Keep the fields of a course that a model needs to read it.

    Parameters
    ----------
    course : dict[str, Any]
        Course object returned by the Canvas API.

    Returns
    -------
    dict[str, Any]
        Dictionary with ``id``, ``name``, ``code``, ``term``, ``status``,
        ``start_at``, ``end_at`` and ``total_students``. Missing fields are
        None.

    Example
    -------
    >>> summarize_course({"id": 1, "name": "AI"})["name"]
    'AI'
    """
    term = course.get("term") or {}
    return {
        "id": course.get("id"),
        "name": course.get("name"),
        "code": course.get("course_code"),
        "term": term.get("name"),
        "status": course.get("workflow_state"),
        "start_at": course.get("start_at"),
        "end_at": course.get("end_at"),
        "total_students": course.get("total_students"),
    }


@report_failures
@paginated
def list_courses() -> dict[str, Any]:
    """List the published courses with an active enrollment for this token.

    Use it first to find the id of a course before calling any other tool.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        One summary per course, or ``{"error": ...}`` when Canvas fails.
    """
    courses = fetch_list(
        "/api/v1/courses",
        {"enrollment_state": "active", "state[]": ["available"]},
    )
    return [summarize_course(course) for course in courses]


@report_failures
@paginated
def get_course(course_id: int) -> dict[str, Any]:
    """Show the name, code, term, dates and number of students of a course.

    Parameters: course_id is the numeric Canvas id of the course, as returned
    by list_courses.

    Returns
    -------
    dict[str, Any]
        Summary of the course, or ``{"error": ...}`` when Canvas fails.
    """
    course = fetch_object(
        f"/api/v1/courses/{course_id}",
        {"include[]": COURSE_INCLUDES},
    )
    return summarize_course(course)


TOOLS = [list_courses, get_course]
