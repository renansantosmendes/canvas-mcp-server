"""Canvas client used by every tool, chosen per request."""

from functools import lru_cache

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.config import load_settings
from canvas_mcp.request_context import current_credentials

CLIENT_CACHE_SIZE = 32


@lru_cache(maxsize=CLIENT_CACHE_SIZE)
def client_for(base_url: str, api_key: str) -> CanvasClient:
    """Return a cached client for one Canvas instance and key.

    Parameters
    ----------
    base_url : str
        Base URL of the Canvas instance.
    api_key : str
        Canvas API key.

    Returns
    -------
    CanvasClient
        Client bound to that instance and key.
    """
    return CanvasClient(base_url, api_key)


def get_canvas_client() -> CanvasClient:
    """Return the client for the current request.

    When the caller sent Canvas headers, the client uses them. Otherwise it
    uses the server settings from the environment.

    Returns
    -------
    CanvasClient
        Client ready to call Canvas.

    Raises
    ------
    CanvasConfigError
        When the request has no headers and the server settings are missing.

    Example
    -------
    >>> client = get_canvas_client()  # doctest: +SKIP
    """
    credentials = current_credentials()
    if credentials is not None:
        return client_for(credentials.base_url, credentials.api_key)
    settings = load_settings()
    return client_for(settings.base_url, settings.token)
