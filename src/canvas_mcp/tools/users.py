"""Tools that read the account of the token owner."""

from typing import Any

from canvas_mcp.tools.common import (
    fetch_list,
    fetch_object,
    report_failures,
    paginated,
)


@report_failures
@paginated
def get_my_account() -> dict[str, Any]:
    """Show the account of the token owner: name, id and login.

    Returns
    -------
    dict[str, Any]
        Canvas user object, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_object("/api/v1/users/self")


@report_failures
@paginated
def get_my_profile() -> dict[str, Any]:
    """Show the profile of the token owner, including the bio and avatar.

    Returns
    -------
    dict[str, Any]
        Canvas profile object, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_object("/api/v1/users/self/profile")


@report_failures
@paginated
def list_my_courses() -> dict[str, Any]:
    """List every course the token owner is enrolled in, in any state.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas course objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/courses")


@report_failures
@paginated
def list_my_favorite_courses() -> dict[str, Any]:
    """List the courses the token owner marked as favorites.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas course objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/favorites/courses")


@report_failures
@paginated
def list_my_todo_items() -> dict[str, Any]:
    """List the to-do items of the token owner, such as pending submissions.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas to-do objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/todo")


@report_failures
@paginated
def list_my_upcoming_events() -> dict[str, Any]:
    """List the upcoming events and due dates of the token owner.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas event objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/upcoming_events")


@report_failures
@paginated
def list_my_missing_submissions() -> dict[str, Any]:
    """List the assignments the token owner has not submitted yet.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas assignment objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/missing_submissions")


@report_failures
@paginated
def list_my_activity_stream() -> dict[str, Any]:
    """List the recent activity of the token owner across all courses.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas activity objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/users/self/activity_stream")


@report_failures
@paginated
def list_my_files() -> dict[str, Any]:
    """List the files stored in the personal files area of the token owner.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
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
