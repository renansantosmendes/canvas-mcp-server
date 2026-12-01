"""Tests for reading and scoping the caller's Canvas credentials."""

import pytest

from canvas_mcp.config import CanvasConfigError
from canvas_mcp.request_context import (
    CanvasCredentials,
    current_credentials,
    read_credentials,
    reset_credentials,
    use_credentials,
)

SUFFIXES = ("instructure.com",)
HEADERS = {
    "x-canvas-base-url": "https://pucminas.instructure.com",
    "x-canvas-api-key": "  secret-key  ",
}


def test_no_headers_means_no_credentials():
    """A request without the Canvas headers keeps the server settings."""
    assert read_credentials({}, SUFFIXES) is None


def test_both_headers_are_read_and_the_key_is_stripped():
    """The base URL is validated and the key is trimmed."""
    credentials = read_credentials(HEADERS, SUFFIXES)

    assert credentials.base_url == "https://pucminas.instructure.com"
    assert credentials.api_key == "secret-key"


@pytest.mark.parametrize(
    "headers",
    [
        {"x-canvas-base-url": "https://pucminas.instructure.com"},
        {"x-canvas-api-key": "secret-key"},
    ],
)
def test_only_one_header_is_refused(headers):
    """The two headers must come together."""
    with pytest.raises(CanvasConfigError, match="both"):
        read_credentials(headers, SUFFIXES)


def test_blank_key_is_refused():
    """A key with only spaces is rejected."""
    headers = {**HEADERS, "x-canvas-api-key": "   "}

    with pytest.raises(CanvasConfigError, match="must not be empty"):
        read_credentials(headers, SUFFIXES)


def test_foreign_host_is_refused():
    """The base URL must pass the host rules."""
    headers = {**HEADERS, "x-canvas-base-url": "https://evil.example.com"}

    with pytest.raises(CanvasConfigError, match="not an allowed"):
        read_credentials(headers, SUFFIXES)


def test_key_is_hidden_from_repr():
    """The API key never appears in logs or debug output."""
    credentials = CanvasCredentials("https://x.instructure.com", "secret-key")

    assert "secret-key" not in repr(credentials)


def test_credentials_are_current_only_until_reset():
    """Use and reset restore the previous credentials."""
    assert current_credentials() is None
    credentials = CanvasCredentials("https://x.instructure.com", "k")

    token = use_credentials(credentials)
    assert current_credentials() == credentials
    reset_credentials(token)

    assert current_credentials() is None
