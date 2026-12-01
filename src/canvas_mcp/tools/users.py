"""Tools that read the account of the token owner."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, fetch_object, report_failures


@report_failures
def get_my_account() -> dict[str, Any]:
    """Show the account of the token owner: name, id and login.

    Returns
    -------
    dict[str, Any]
        Canvas user object, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_object("/api/v1/users/self")


@report_failures
def get_my_profile() -> dict[str, Any]:
    """Show the profile of the token owner, including the bio and avatar.

    Returns
    -------
    dict[str, Any]
        Canvas profile object, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_object("/api/v1/users/self/profile")


@report_failures
def list_my_courses() -> list[dict[str, Any]] | dict[str, str]:
    """List every course the token owner is enrolled in, in any state.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas course objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/courses")


@report_failures
def list_my_favorite_courses() -> list[dict[str, Any]] | dict[str, str]:
    """List the courses the token owner marked as favorites.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas course objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/favorites/courses")


@report_failures
def list_my_todo_items() -> list[dict[str, Any]] | dict[str, str]:
    """List the to-do items of the token owner, such as pending submissions.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas to-do objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/todo")


@report_failures
def list_my_upcoming_events() -> list[dict[str, Any]] | dict[str, str]:
    """List the upcoming events and due dates of the token owner.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas event objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/upcoming_events")


@report_failures
def list_my_missing_submissions() -> list[dict[str, Any]] | dict[str, str]:
    """List the assignments the token owner has not submitted yet.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas assignment objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/missing_submissions")


@report_failures
def list_my_activity_stream() -> list[dict[str, Any]] | dict[str, str]:
    """List the recent activity of the token owner across all courses.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas activity objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/activity_stream")


@report_failures
def list_my_files() -> list[dict[str, Any]] | dict[str, str]:
    """List the files stored in the personal files area of the token owner.

    Returns
    -------
    list[dict[str, Any]] | dict[str, str]
        Canvas file objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/files")


TOOLS = [
    get_my_account,
    get_my_profile,
    list_my_courses,
    list_my_favorite_courses,
    list_my_todo_items,
    list_my_upcoming_events,
    list_my_missing_submissions,
    list_my_activity_stream,
    list_my_files,
]
