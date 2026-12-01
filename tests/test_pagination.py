"""Tests for the paging of list tools."""

import inspect

import httpx

from canvas_mcp.tools.common import MAX_LIMIT, paginate, paginated
from canvas_mcp.tools.courses import list_courses
from canvas_mcp.tools.modules import list_modules


def test_paginate_returns_one_page_and_the_total():
    """The page holds the requested items and the total is the full count."""
    page = paginate(list(range(10)), limit=3, offset=2)

    assert page == {
        "total": 10,
        "offset": 2,
        "limit": 3,
        "returned": 3,
        "has_more": True,
        "items": [2, 3, 4],
    }


def test_last_page_has_no_more_items():
    """The final page reports that nothing follows it."""
    page = paginate(list(range(5)), limit=10, offset=0)

    assert page["has_more"] is False
    assert page["returned"] == 5


def test_limit_is_capped_at_the_maximum():
    """A very large limit cannot pull the whole list into one response."""
    page = paginate(list(range(500)), limit=10_000, offset=0)

    assert page["limit"] == MAX_LIMIT
    assert len(page["items"]) == MAX_LIMIT


def test_invalid_paging_arguments_become_an_error_result(use_canvas):
    """A limit below 1 or a negative offset is reported, not raised."""
    use_canvas(lambda request: httpx.Response(200, json=[]))

    assert "error" in list_courses(limit=0)
    assert "error" in list_courses(offset=-1)


def test_list_tools_expose_limit_and_offset_in_their_signature():
    """MCP clients and the documentation see the paging arguments."""
    parameters = inspect.signature(list_modules).parameters

    assert parameters["limit"].default == 25
    assert parameters["offset"].default == 0


def test_paged_wrapper_keeps_the_original_arguments():
    """Arguments of the tool still reach the function."""

    @paginated
    def items(prefix: str) -> list[str]:
        """Return three items that start with the prefix.

        Parameters
        ----------
        prefix : str
            Text placed before each item.

        Returns
        -------
        list[str]
            The items.
        """
        return [f"{prefix}{number}" for number in range(3)]

    result = items("x", limit=2, offset=1)

    assert result["items"] == ["x1", "x2"]
    assert result["total"] == 3
