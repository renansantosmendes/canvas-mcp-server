"""Tools that read conversations, the calendar and the planner."""

from typing import Any

from canvas_mcp.tools.common import fetch_list, report_failures, paginated


@report_failures
@paginated
def list_conversations() -> dict[str, Any]:
    """List the message conversations of the token owner.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas conversation objects, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list("/api/v1/conversations")


@report_failures
@paginated
def list_calendar_events(
    start_date: str = "",
    end_date: str = "",
) -> dict[str, Any]:
    """List calendar events between two dates.

    Parameters: start_date and end_date use the ISO format, such as
    '2026-12-01'. Leave them empty to use Canvas' default range.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas calendar event objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(
        "/api/v1/calendar_events",
        _date_range(start_date, end_date),
    )


@report_failures
@paginated
def list_planner_items(
    start_date: str = "",
    end_date: str = "",
) -> dict[str, Any]:
    """List the planner items, such as assignments and quizzes, in a range.

    Parameters: start_date and end_date use the ISO format, such as
    '2026-12-01'. Leave them empty to use Canvas' default range.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas planner items, or ``{"error": ...}`` when Canvas fails.
    """
    return fetch_list(
        "/api/v1/planner/items",
        _date_range(start_date, end_date),
    )


def _date_range(start_date: str, end_date: str) -> dict[str, str]:
    """Build the start and end query parameters, skipping empty values.

    Parameters
    ----------
    start_date : str
        Start of the range, in ISO format, or empty.
    end_date : str
        End of the range, in ISO format, or empty.

    Returns
    -------
    dict[str, str]
        Query parameters for the dates that were given.
    """
    params: dict[str, str] = {}
    if start_date.strip():
        params["start_date"] = start_date.strip()
    if end_date.strip():
        params["end_date"] = end_date.strip()
    return params


TOOLS = [list_conversations, list_calendar_events, list_planner_items]
