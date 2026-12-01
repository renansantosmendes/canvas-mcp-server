"""Tools that read the content of a course: pages, files and discussions."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures


@report_failures
def list_pages(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the wiki pages of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas page objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/pages")


@report_failures
def list_course_files(course_id: int) -> list[dict[str, Any]] | dict[str, str]:
    """List the files uploaded to a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas file objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/files")


@report_failures
def list_discussion_topics(
    course_id: int,
) -> list[dict[str, Any]] | dict[str, str]:
    """List the discussion topics and announcements of a course.

    Parameters: course_id is the numeric Canvas id of the course.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas discussion topic objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/courses/{course_id}/discussion_topics")


TOOLS = [list_pages, list_course_files, list_discussion_topics]
