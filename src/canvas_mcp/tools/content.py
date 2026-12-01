"""Tools that read the content of a course: pages, files and discussions."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures, paginated


@report_failures
@paginated
def list_pages(course_id: int) -> dict[str, Any]:
    """List the wiki pages of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas page objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/pages")


@report_failures
@paginated
def list_course_files(course_id: int) -> dict[str, Any]:
    """List the files uploaded to a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas file objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/files")


@report_failures
@paginated
def list_discussion_topics(
    course_id: int,
) -> dict[str, Any]:
    """List the discussion topics and announcements of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas discussion topic objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/discussion_topics")


TOOLS = [list_pages, list_course_files, list_discussion_topics]
