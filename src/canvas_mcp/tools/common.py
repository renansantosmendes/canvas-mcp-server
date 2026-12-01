"""Helpers shared by the Canvas tools."""

import functools
from collections.abc import Callable
from typing import Any

from canvas_mcp.canvas.errors import CanvasError
from canvas_mcp.config import CanvasConfigError


def report_failures(function: Callable[..., Any]) -> Callable[..., Any]:
    """Turn Canvas and configuration failures into an error result.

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
        try:
            return function(*args, **kwargs)
        except (CanvasError, CanvasConfigError, ValueError) as error:
            return {"error": str(error)}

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
