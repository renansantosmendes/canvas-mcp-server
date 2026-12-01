"""Tools that read the analytics of a course."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures


@report_failures
def get_course_activity(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """Show the daily page views and participation of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        One entry per day, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/analytics/activity")


@report_failures
def get_assignment_analytics(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """Show the submission statistics of each assignment of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        One entry per assignment, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/analytics/assignments")


TOOLS = [get_course_activity, get_assignment_analytics]
