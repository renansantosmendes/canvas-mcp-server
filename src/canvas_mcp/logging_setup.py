"""Logging configuration of the Canvas MCP server."""

import logging
import os
import sys
from collections.abc import Mapping

LOG_LEVEL_VARIABLE = "LOG_LEVEL"
DEFAULT_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"
PACKAGE_LOGGER = "canvas_mcp"
NOISY_LIBRARY_LOGGERS = ("httpx", "httpcore")


def configure_logging(environ: Mapping[str, str] | None = None) -> int:
    """Set up the server logs from the LOG_LEVEL variable.

    Logs go to standard output, which Vercel collects in its runtime logs.
    The HTTP client library logs at WARNING, so request URLs with query
    parameters are not written by default. Calling this more than once is
    safe.

    Parameters
    ----------
    environ : Mapping[str, str] | None
        Variables to read. None uses ``os.environ``.

    Returns
    -------
    int
        Numeric level that was applied. Unknown names fall back to INFO.

    Example
    -------
    >>> configure_logging({"LOG_LEVEL": "debug"})
    10
    """
    variables = os.environ if environ is None else environ
    name = variables.get(LOG_LEVEL_VARIABLE, DEFAULT_LEVEL).strip().upper()
    level = getattr(logging, name, None)
    if not isinstance(level, int):
        level = logging.INFO
    package_logger = logging.getLogger(PACKAGE_LOGGER)
    package_logger.setLevel(level)
    if not package_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
        package_logger.addHandler(handler)
        package_logger.propagate = False
    for library in NOISY_LIBRARY_LOGGERS:
        logging.getLogger(library).setLevel(logging.WARNING)
    return level
