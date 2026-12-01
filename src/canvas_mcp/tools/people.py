"""Tools that read the people and groups of a course."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures


@report_failures
def list_course_users(
    course_id: int,
    enrollment_type: str = "student",
) -> list[dict[str, Any]] | dict[str, str]:
    """List the people enrolled in a course, filtered by role.

    Parameters: course_id is the numeric Canvas id of the course;
    enrollment_type is the role to list, such as 'student', 'teacher' or
    'ta'. Use an empty string to list every role.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas user objects, or ``{"error": ...}`` when Canvas fails.
    """
    params: dict[str, Any] = {}
    if enrollment_type:
        params["enrollment_type[]"] = [enrollment_type]
    return fetch_list(f"/api/v1/courses/{course_id}/users", params)


@report_failures
def list_enrollments(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the enrollments of a course, with role and state of each person.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas enrollment objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/enrollments")


@report_failures
def list_sections(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the sections of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas section objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/sections")


@report_failures
def list_groups(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the student groups of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas group objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/groups")


TOOLS = [list_course_users, list_enrollments, list_sections, list_groups]
