"""Tools that read the people and groups of a course."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures, paginated


@report_failures
@paginated
def list_course_users(
    course_id: int,
    enrollment_type: str = "student",
) -> dict[str, Any]:
    """List the people enrolled in a course, filtered by role.

    Parameters: course_id is the numeric Canvas id of the course;
    enrollment_type is the role to list, such as 'student', 'teacher' or
    'ta'. Use an empty string to list every role.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas user objects, or ``{"error": ...}`` when Canvas fails.
    """
    params: dict[str, Any] = {}
    if enrollment_type:
        params["enrollment_type[]"] = [enrollment_type]
    return fetch_list(f"/api/v1/courses/{course_id}/users", params)


@report_failures
@paginated
def list_enrollments(course_id: int) -> dict[str, Any]:
    """List the enrollments of a course, with role and state of each person.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas enrollment objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/enrollments")


@report_failures
@paginated
def list_sections(course_id: int) -> dict[str, Any]:
    """List the sections of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas section objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/sections")


@report_failures
@paginated
def list_groups(course_id: int) -> dict[str, Any]:
    """List the student groups of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas group objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/groups")


TOOLS = [list_course_users, list_enrollments, list_sections, list_groups]
