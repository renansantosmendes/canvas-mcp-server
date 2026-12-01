"""Shared Canvas client used by every tool."""

from functools import lru_cache

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.config import load_settings


@lru_cache(maxsize=1)
def get_canvas_client() -> CanvasClient:
    """Return the Canvas client, created once from the environment.

    Returns
    -------
    CanvasClient
        Client shared by all the tools of this process.

    Raises
    ------
    CanvasConfigError
        When ``CANVAS_API_KEY`` is not set.

    Example
    -------
    >>> client = get_canvas_client()  # doctest: +SKIP
    """
    settings = load_settings()
    return CanvasClient(settings.base_url, settings.token)
