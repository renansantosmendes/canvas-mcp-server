"""Helpers shared by the Canvas tools."""

import functools
import inspect
import logging
import time
from collections.abc import Callable, Mapping
from typing import Any

from canvas_mcp.canvas.errors import CanvasError
from canvas_mcp.config import CanvasConfigError
from canvas_mcp.canvas.client import FormFields
from canvas_mcp.dependencies import get_canvas_client

PAGE_SIZE = 100
DEFAULT_LIMIT = 25
MAX_LIMIT = 100
LOGGER = logging.getLogger(__name__)


def report_failures(function: Callable[..., Any]) -> Callable[..., Any]:
    """Turn Canvas, configuration and validation failures into an error result.

    A tool that fails returns ``{"error": "..."}`` instead of raising, so the
    model reads the problem and the MCP session keeps working.

    Parameters
    ----------
    function : Callable[..., Any]
        Tool function to wrap. Its signature is preserved.

    Returns
    -------
    Callable[..., Any]
        Wrapped function that returns the error dictionary on failure.

    Example
    -------
    >>> @report_failures
    ... def list_things() -> list[str]:
    ...     return []
    """

    @functools.wraps(function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """Call the tool and convert known failures into an error dictionary.

        Parameters
        ----------
        *args : Any
            Positional arguments of the tool.
        **kwargs : Any
            Keyword arguments of the tool.

        Returns
        -------
        Any
            The result of the tool, or ``{"error": message}``.
        """
        started = time.perf_counter()
        try:
            result = function(*args, **kwargs)
        except (CanvasError, CanvasConfigError, ValueError) as error:
            LOGGER.warning(
                "Tool %s failed after %.0f ms: %s",
                function.__name__,
                _elapsed_ms(started),
                error,
            )
            return {"error": str(error)}
        LOGGER.info(
            "Tool %s completed in %.0f ms",
            function.__name__,
            _elapsed_ms(started),
        )
        if isinstance(result, list):
            LOGGER.debug(
                "Tool %s returned %d items", function.__name__, len(result)
            )
        return result

    return wrapper


def require_text(value: str, field_name: str) -> str:
    """Strip a text argument and reject an empty one.

    Parameters
    ----------
    value : str
        Text received from the model.
    field_name : str
        Name of the argument, used in the message.

    Returns
    -------
    str
        The text without surrounding spaces.

    Raises
    ------
    ValueError
        When the text is empty after removing the spaces.
    """
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} must not be empty.")
    return cleaned


def fetch_list(
    path: str,
    params: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Read every page of a Canvas list endpoint.

    Parameters
    ----------
    path : str
        Path of the endpoint, starting with ``/api/v1``.
    params : Mapping[str, Any] | None
        Extra query parameters. ``per_page`` is set by this helper.

    Returns
    -------
    list[dict[str, Any]]
        Items of all the pages, as returned by Canvas.
    """
    query = {"per_page": PAGE_SIZE, **(params or {})}
    return get_canvas_client().get_all(path, query)


def fetch_object(
    path: str,
    params: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Read a single Canvas object.

    Parameters
    ----------
    path : str
        Path of the endpoint, starting with ``/api/v1``.
    params : Mapping[str, Any] | None
        Extra query parameters.

    Returns
    -------
    dict[str, Any]
        The object, as returned by Canvas.
    """
    return get_canvas_client().get_one(path, params)


def post_form(
    path: str,
    form: FormFields,
) -> dict[str, Any]:
    """Send a form POST to Canvas and return the created object.

    Parameters
    ----------
    path : str
        Path of the endpoint, starting with ``/api/v1``.
    form : FormFields
        Form fields, as a mapping or as a list of name and value pairs.

    Returns
    -------
    dict[str, Any]
        The object created by Canvas.
    """
    return get_canvas_client().post(path, form)


def _elapsed_ms(started: float) -> float:
    """Milliseconds elapsed since a performance counter reading.

    Parameters
    ----------
    started : float
        Reading taken with ``time.perf_counter`` before the work started.

    Returns
    -------
    float
        Elapsed time in milliseconds.
    """
    return (time.perf_counter() - started) * 1000


def paginate(items: list[Any], limit: int, offset: int) -> dict[str, Any]:
    """Return one page of a list, together with the total number of items.

    Parameters
    ----------
    items : list[Any]
        Every item of the list.
    limit : int
        Maximum number of items to return. Capped at MAX_LIMIT.
    offset : int
        Number of items to skip from the start of the list.

    Returns
    -------
    dict[str, Any]
        Keys ``total``, ``offset``, ``limit``, ``returned``, ``has_more`` and
        ``items``.

    Raises
    ------
    ValueError
        When limit is below 1 or offset is negative.

    Example
    -------
    >>> paginate([1, 2, 3], limit=2, offset=0)["items"]
    [1, 2]
    """
    if limit < 1 or offset < 0:
        raise ValueError(
            "limit must be at least 1 and offset must not be negative."
        )
    capped = min(limit, MAX_LIMIT)
    page = items[offset : offset + capped]
    return {
        "total": len(items),
        "offset": offset,
        "limit": capped,
        "returned": len(page),
        "has_more": offset + len(page) < len(items),
        "items": page,
    }


def paginated(function: Callable[..., Any]) -> Callable[..., Any]:
    """Add ``limit`` and ``offset`` to a list tool and paginate its result.

    The wrapped function still returns the full list. The decorator takes the
    page arguments, slices the list, and exposes both arguments in the tool
    signature, so the MCP client and the documentation show them.

    Parameters
    ----------
    function : Callable[..., Any]
        Tool function whose result is a list.

    Returns
    -------
    Callable[..., Any]
        Wrapped function that returns one page of the list.

    Example
    -------
    >>> @paginated
    ... def numbers() -> list[int]:
    ...     return [1, 2, 3]
    """

    @functools.wraps(function)
    def wrapper(
        *args: Any,
        limit: int = DEFAULT_LIMIT,
        offset: int = 0,
        **kwargs: Any,
    ) -> Any:
        """Call the tool and return the requested page of its list.

        Parameters
        ----------
        *args : Any
            Positional arguments of the tool.
        limit : int
            Maximum number of items to return.
        offset : int
            Number of items to skip.
        **kwargs : Any
            Keyword arguments of the tool.

        Returns
        -------
        Any
            One page of the list, or the error dictionary from the tool.
        """
        items = function(*args, **kwargs)
        if isinstance(items, list):
            return paginate(items, limit, offset)
        return items

    signature = inspect.signature(function)
    wrapper.__signature__ = signature.replace(
        parameters=[
            *signature.parameters.values(),
            inspect.Parameter(
                "limit",
                inspect.Parameter.KEYWORD_ONLY,
                default=DEFAULT_LIMIT,
                annotation=int,
            ),
            inspect.Parameter(
                "offset",
                inspect.Parameter.KEYWORD_ONLY,
                default=0,
                annotation=int,
            ),
        ],
    )
    return wrapper
