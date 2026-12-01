"""Canvas credentials sent by the caller for the current request."""

from collections.abc import Mapping
from contextvars import ContextVar, Token
from dataclasses import dataclass, field

from canvas_mcp.config import CanvasConfigError
from canvas_mcp.hosts import validate_canvas_base_url

BASE_URL_HEADER = "x-canvas-base-url"
API_KEY_HEADER = "x-canvas-api-key"


@dataclass(frozen=True)
class CanvasCredentials:
    """Canvas instance and key chosen by the caller of one request.

    Parameters
    ----------
    base_url : str
        Validated base URL of the Canvas instance.
    api_key : str
        Canvas API key. It is hidden from ``repr`` so it never reaches logs.
    """

    base_url: str
    api_key: str = field(repr=False)


_CURRENT: ContextVar[CanvasCredentials | None] = ContextVar(
    "canvas_credentials",
    default=None,
)


def current_credentials() -> CanvasCredentials | None:
    """Return the credentials of the request being handled, if any.

    Returns
    -------
    CanvasCredentials | None
        Credentials sent in the headers of this request, or None when the
        request did not send any.
    """
    return _CURRENT.get()


def use_credentials(credentials: CanvasCredentials | None) -> Token:
    """Make the given credentials current until the token is reset.

    Parameters
    ----------
    credentials : CanvasCredentials | None
        Credentials for the request, or None to clear them.

    Returns
    -------
    Token
        Token to pass to ``reset_credentials`` when the request ends.
    """
    return _CURRENT.set(credentials)


def reset_credentials(token: Token) -> None:
    """Restore the credentials that were current before ``use_credentials``.

    Parameters
    ----------
    token : Token
        Token returned by ``use_credentials``.
    """
    _CURRENT.reset(token)


def read_credentials(
    headers: Mapping[str, str],
    allowed_suffixes: tuple[str, ...],
) -> CanvasCredentials | None:
    """Read the Canvas credentials from the headers of a request.

    The caller sends both ``X-Canvas-Base-URL`` and ``X-Canvas-API-Key``, or
    neither. With neither, the server uses its own environment settings.

    Parameters
    ----------
    headers : Mapping[str, str]
        Request headers, with lower-case names.
    allowed_suffixes : tuple[str, ...]
        Host suffixes that the base URL must end with.

    Returns
    -------
    CanvasCredentials | None
        Validated credentials, or None when the request sent neither header.

    Raises
    ------
    CanvasConfigError
        When only one header is sent, the key is blank, or the base URL is
        not allowed.
    """
    base_url = headers.get(BASE_URL_HEADER)
    api_key = headers.get(API_KEY_HEADER)
    if base_url is None and api_key is None:
        return None
    if base_url is None or api_key is None:
        raise CanvasConfigError(
            "Send both X-Canvas-Base-URL and X-Canvas-API-Key, or neither."
        )
    key = api_key.strip()
    if not key:
        raise CanvasConfigError("X-Canvas-API-Key must not be empty.")
    return CanvasCredentials(
        base_url=validate_canvas_base_url(base_url, allowed_suffixes),
        api_key=key,
    )
