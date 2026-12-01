"""Helpers shared by the Canvas tools."""

import functools
import logging
import time
from collections.abc import Callable, Mapping
from typing import Any

from canvas_mcp.canvas.errors import CanvasError
from canvas_mcp.config import CanvasConfigError
from canvas_mcp.canvas.client import FormFields
from canvas_mcp.dependencies import get_canvas_client

PAGE_SIZE = 100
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
