"""HTTP middleware that makes the caller's Canvas credentials current."""

import logging
import time
from collections.abc import Awaitable, Callable

from fastapi import Request
from fastapi.responses import JSONResponse, Response

from canvas_mcp.config import CanvasConfigError
from canvas_mcp.hosts import allowed_host_suffixes
from canvas_mcp.request_context import (
    read_credentials,
    reset_credentials,
    use_credentials,
)

LOGGER = logging.getLogger(__name__)


async def canvas_credentials_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Set the caller's Canvas credentials and log the request.

    Requests without the Canvas headers keep using the server settings.
    Requests with invalid headers are refused with HTTP 400 before any tool
    runs. Logs record the method, the path, the status, the duration and
    where the credentials came from, but never the API key.

    Parameters
    ----------
    request : Request
        Incoming HTTP request.
    call_next : Callable[[Request], Awaitable[Response]]
        Function that runs the rest of the application.

    Returns
    -------
    Response
        The application response, or an HTTP 400 error for invalid headers.
    """
    started = time.perf_counter()
    try:
        credentials = read_credentials(
            request.headers,
            allowed_host_suffixes(),
        )
    except CanvasConfigError as error:
        LOGGER.warning(
            "Refused %s %s: %s",
            request.method,
            request.url.path,
            error,
        )
        return JSONResponse({"error": str(error)}, status_code=400)
    LOGGER.debug(
        "Credentials for %s %s come from %s",
        request.method,
        request.url.path,
        "request headers" if credentials else "server settings",
    )
    token = use_credentials(credentials)
    try:
        response = await call_next(request)
    finally:
        reset_credentials(token)
    LOGGER.info(
        "%s %s -> %d in %.0f ms",
        request.method,
        request.url.path,
        response.status_code,
        (time.perf_counter() - started) * 1000,
    )
    return response
