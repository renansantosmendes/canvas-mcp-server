"""Tools that read the configuration of a course: tabs, features and tools."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, fetch_object, report_failures


@report_failures
def list_course_tabs(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the navigation tabs of a course and whether each is hidden.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas tab objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/tabs")


@report_failures
def get_course_settings(course_id: int) -> dict[str, Any]:
    """Show the settings of a course, such as visibility and grading options.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        Canvas course settings, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_object(f"/api/v1/courses/{course_id}/settings")


@report_failures
def list_course_features(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """List the Canvas features that are enabled or available for a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas feature objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/features")


@report_failures
def list_external_tools(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """List the external LTI tools installed in a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas external tool objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/external_tools")


@report_failures
def list_content_migrations(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """List the content imports and copies made into a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas content migration objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/content_migrations")


@report_failures
def list_collaborations(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """List the collaborative documents of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas collaboration objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/collaborations")


TOOLS = [
    list_course_tabs,
    get_course_settings,
    list_course_features,
    list_external_tools,
    list_content_migrations,
    list_collaborations,
]
