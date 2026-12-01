"""Validation of the Canvas base URLs that callers are allowed to use."""

import ipaddress
import os
from collections.abc import Mapping
from urllib.parse import urlsplit

from canvas_mcp.config import CanvasConfigError

ALLOWED_HOSTS_VARIABLE = "CANVAS_ALLOWED_HOSTS"
DEFAULT_ALLOWED_SUFFIXES = ("instructure.com",)
HTTPS_SCHEME = "https"
DEFAULT_HTTPS_PORT = 443


def allowed_host_suffixes(
    environ: Mapping[str, str] | None = None,
) -> tuple[str, ...]:
    """Read the host suffixes that Canvas base URLs may end with.

    Parameters
    ----------
    environ : Mapping[str, str] | None
        Variables to read. None uses ``os.environ``.

    Returns
    -------
    tuple[str, ...]
        Lower-case suffixes, such as ``instructure.com``. The default is
        ``instructure.com`` when ``CANVAS_ALLOWED_HOSTS`` is not set.

    Example
    -------
    >>> allowed_host_suffixes({"CANVAS_ALLOWED_HOSTS": "example.edu"})
    ('example.edu',)
    """
    variables = os.environ if environ is None else environ
    raw = variables.get(ALLOWED_HOSTS_VARIABLE, "")
    suffixes = tuple(
        item.strip().lower().lstrip(".")
        for item in raw.split(",")
        if item.strip()
    )
    return suffixes or DEFAULT_ALLOWED_SUFFIXES


def validate_canvas_base_url(
    base_url: str,
    allowed_suffixes: tuple[str, ...],
) -> str:
    """Check that a Canvas base URL is safe to send credentials to.

    The URL must use HTTPS, name a host (not an IP address), carry no user
    name or password, use the default port, and end with one of the allowed
    suffixes. Only the scheme and host are returned, so the path is dropped.

    Parameters
    ----------
    base_url : str
        Base URL sent by the caller, such as
        ``https://school.instructure.com``.
    allowed_suffixes : tuple[str, ...]
        Host suffixes that are accepted.

    Returns
    -------
    str
        Normalized base URL, such as ``https://school.instructure.com``.

    Raises
    ------
    CanvasConfigError
        When the URL breaks one of the rules above.

    Example
    -------
    >>> validate_canvas_base_url(
    ...     "https://x.instructure.com/",
    ...     ("instructure.com",),
    ... )
    'https://x.instructure.com'
    """
    parts = urlsplit(base_url.strip())
    if parts.scheme != HTTPS_SCHEME:
        raise CanvasConfigError(
            "The Canvas base URL must start with https://."
        )
    if parts.username or parts.password:
        raise CanvasConfigError(
            "The Canvas base URL must not contain credentials."
        )
    if parts.port not in (None, DEFAULT_HTTPS_PORT):
        raise CanvasConfigError(
            "The Canvas base URL must use the default port."
        )
    host = (parts.hostname or "").lower()
    if not host:
        raise CanvasConfigError(
            "The Canvas base URL must include a host name."
        )
    if _is_ip_address(host):
        raise CanvasConfigError(
            "The Canvas base URL must be a host name, not an IP address."
        )
    if not any(_matches_suffix(host, suffix) for suffix in allowed_suffixes):
        raise CanvasConfigError(
            f"The host {host} is not an allowed Canvas host."
        )
    return f"{HTTPS_SCHEME}://{host}"


def _matches_suffix(host: str, suffix: str) -> bool:
    """Tell whether a host equals a suffix or is a subdomain of it.

    Parameters
    ----------
    host : str
        Lower-case host name.
    suffix : str
        Lower-case domain suffix.

    Returns
    -------
    bool
        True for ``suffix`` itself or for any subdomain of it.
    """
    return host == suffix or host.endswith(f".{suffix}")


def _is_ip_address(host: str) -> bool:
    """Tell whether a host is an IPv4 or IPv6 literal.

    Parameters
    ----------
    host : str
        Host name to check.

    Returns
    -------
    bool
        True when the host parses as an IP address.
    """
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True
