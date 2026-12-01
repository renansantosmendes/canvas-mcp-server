"""Tools that read the assignments and their grouping in a course."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures


@report_failures
def list_assignments(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the assignments of a course, with due dates and points.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas assignment objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/assignments")


@report_failures
def list_assignment_groups(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """List the assignment groups of a course and their weights.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas assignment group objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/assignment_groups")


TOOLS = [list_assignments, list_assignment_groups]
