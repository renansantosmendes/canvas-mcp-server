"""Tests for the accounts read tools."""

import pytest

from canvas_mcp.tools import accounts

LIST_PAYLOAD = [{"id": 1}]
OBJECT_PAYLOAD = {"id": 1}

CASES = [
    (
        accounts.list_terms,
        {},
        '/api/v1/accounts/1/terms',
        OBJECT_PAYLOAD,
    ),
    (
        accounts.list_account_outcome_groups,
        {'account_id': 2},
        '/api/v1/accounts/2/outcome_groups',
        LIST_PAYLOAD,
    ),
]


@pytest.mark.parametrize(
    "tool, arguments, path, payload",
    CASES,
    ids=[case[0].__name__ for case in CASES],
)
def test_read_tool_returns_canvas_data(
    check_read_tool,
    tool,
    arguments,
    path,
    payload,
):
    """Each read tool sends a GET to its endpoint and returns its data."""
    check_read_tool(tool, arguments, path, payload)
