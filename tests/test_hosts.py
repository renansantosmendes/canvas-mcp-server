"""Tests for the Canvas base URL validation."""

import pytest

from canvas_mcp.config import CanvasConfigError
from canvas_mcp.hosts import allowed_host_suffixes, validate_canvas_base_url

SUFFIXES = ("instructure.com",)


@pytest.mark.parametrize(
    "base_url, expected",
    [
        (
            "https://pucminas.instructure.com",
            "https://pucminas.instructure.com",
        ),
        ("https://school.instructure.com/", "https://school.instructure.com"),
        (
            "https://PUCMINAS.Instructure.com",
            "https://pucminas.instructure.com",
        ),
        ("https://instructure.com", "https://instructure.com"),
        (
            "https://school.instructure.com/courses/1",
            "https://school.instructure.com",
        ),
    ],
)
def test_accepts_canvas_hosts_and_normalizes_them(base_url, expected):
    """Subdomains of an allowed suffix are accepted and normalized."""
    assert validate_canvas_base_url(base_url, SUFFIXES) == expected


@pytest.mark.parametrize(
    "base_url, message",
    [
        ("http://pucminas.instructure.com", "https://"),
        ("https://user:pass@pucminas.instructure.com", "credentials"),
        ("https://pucminas.instructure.com:8443", "default port"),
        ("https://192.168.0.10", "not an IP address"),
        ("https://[::1]", "not an IP address"),
        ("https://localhost", "not an allowed"),
        ("https://evil.example.com", "not an allowed"),
        ("https://instructure.com.evil.example", "not an allowed"),
        ("https://evilinstructure.com", "not an allowed"),
        ("https://", "host name"),
    ],
)
def test_rejects_unsafe_or_foreign_urls(base_url, message):
    """Plain HTTP, credentials, IPs and foreign hosts are refused."""
    with pytest.raises(CanvasConfigError, match=message):
        validate_canvas_base_url(base_url, SUFFIXES)


def test_default_allowed_suffix_is_instructure():
    """Without CANVAS_ALLOWED_HOSTS only instructure.com is allowed."""
    assert allowed_host_suffixes({}) == ("instructure.com",)


def test_allowed_suffixes_are_read_from_the_environment():
    """CANVAS_ALLOWED_HOSTS replaces the default list."""
    environ = {"CANVAS_ALLOWED_HOSTS": " .Example.edu , canvas.uni.br, "}

    assert allowed_host_suffixes(environ) == ("example.edu", "canvas.uni.br")
