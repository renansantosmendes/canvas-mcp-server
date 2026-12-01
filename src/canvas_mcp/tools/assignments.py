"""Tools that read the assignments and their grouping in a course."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures, paginated


@report_failures
@paginated
def list_assignments(course_id: int) -> dict[str, Any]:
    """List the assignments of a course, with due dates and points.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas assignment objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/assignments")


@report_failures
@paginated
def list_assignment_groups(
    course_id: int,
) -> dict[str, Any]:
    """List the assignment groups of a course and their weights.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas assignment group objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/assignment_groups")


TOOLS = [list_assignments, list_assignment_groups]
