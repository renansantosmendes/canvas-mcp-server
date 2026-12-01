"""Settings of the Canvas MCP server, read from environment variables."""

import os
from collections.abc import Mapping
from dataclasses import dataclass

class CanvasConfigError(RuntimeError):
    """Raised when a required setting is missing."""


@dataclass(frozen=True)
class CanvasSettings:
    """Connection settings of the Canvas instance.

    Parameters
    ----------
    base_url : str
        Base URL of the Canvas instance, without a trailing slash.
    token : str
        Canvas API access token. Never printed or returned by a tool.
    """

    base_url: str
    token: str


def load_settings(environ: Mapping[str, str] | None = None) -> CanvasSettings:
    """Read the Canvas settings from the environment.

    Parameters
    ----------
    environ : Mapping[str, str] | None
        Variables to read. None uses ``os.environ``.

    Returns
    -------
    CanvasSettings
        Settings ready to build a client.

    Raises
    ------
    CanvasConfigError
        When ``CANVAS_API_KEY`` or ``CANVAS_BASE_URL`` is missing or
        empty.

    Example
    -------
    >>> load_settings(
    ...     {
    ...         "CANVAS_API_KEY": "abc",
    ...         "CANVAS_BASE_URL": "https://canvas.example.com",
    ...     }
    ... ).base_url
    'https://canvas.example.com'
    """
    variables = os.environ if environ is None else environ
    token = variables.get("CANVAS_API_KEY", "").strip()
    if not token:
        raise CanvasConfigError(
            "CANVAS_API_KEY is not set on this deployment."
        )
    base_url = variables.get("CANVAS_BASE_URL", "").strip()
    if not base_url:
        raise CanvasConfigError(
            "CANVAS_BASE_URL is not set on this deployment."
        )
    return CanvasSettings(base_url=base_url.rstrip("/"), token=token)
