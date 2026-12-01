"""Tools that read the analytics of a course."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures, paginated


@report_failures
@paginated
def get_course_activity(
    course_id: int,
) -> dict[str, Any]:
    """Show the daily page views and participation of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        One entry per day, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/analytics/activity")


@report_failures
@paginated
def get_assignment_analytics(
    course_id: int,
) -> dict[str, Any]:
    """Show the submission statistics of each assignment of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        One entry per assignment, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/analytics/assignments")


TOOLS = [get_course_activity, get_assignment_analytics]
