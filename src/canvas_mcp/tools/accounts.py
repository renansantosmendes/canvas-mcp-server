"""Tools that read the institution level data of an account."""

from typing import Any

from canvas_mcp.tools.common import (
    fetch_list,
    fetch_object,
    report_failures,
    paginated,
)

DEFAULT_ACCOUNT_ID = 1


@report_failures
@paginated
def list_terms(
    account_id: int = DEFAULT_ACCOUNT_ID,
) -> dict[str, Any]:
    """List the academic terms of an account, such as 2026/2.

    Parameters: account_id is the numeric Canvas id of the account. Use 1 for
    the root account of the instance.

    Returns
    -------
    dict[str, Any]
        Canvas object with the ``enrollment_terms`` list, or ``{"error": ...}``
        when Canvas fails.
    """
    return fetch_object(f"/api/v1/accounts/{account_id}/terms")


@report_failures
@paginated
def list_account_outcome_groups(
    account_id: int = DEFAULT_ACCOUNT_ID,
) -> dict[str, Any]:
    """List the learning outcome groups defined at the account level.

    Parameters: account_id is the numeric Canvas id of the account. Use 1 for
    the root account of the instance.

    Returns
    -------
    dict[str, Any]
        One page of the list, with ``total`` and ``items``.
        Canvas outcome group objects, or ``{"error": ...}`` on failure.
    """
    return fetch_list(f"/api/v1/accounts/{account_id}/outcome_groups")


TOOLS = [list_terms, list_account_outcome_groups]
