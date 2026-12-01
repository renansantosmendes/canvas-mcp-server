"""Tests for choosing the Canvas client of a request."""

import pytest

from canvas_mcp import dependencies
from canvas_mcp.config import CanvasConfigError
from canvas_mcp.request_context import (
    CanvasCredentials,
    reset_credentials,
    use_credentials,
)


@pytest.fixture(autouse=True)
def clear_client_cache():
    """Start every test with an empty client cache.

    Yields
    ------
    None
        Control returns to the test.
    """
    dependencies.client_for.cache_clear()
    yield
    dependencies.client_for.cache_clear()


def test_request_credentials_win_over_the_server_settings(monkeypatch):
    """With caller credentials, the client uses them, not the environment."""
    monkeypatch.setenv("CANVAS_BASE_URL", "https://server.instructure.com")
    monkeypatch.setenv("CANVAS_API_KEY", "server-key")
    token = use_credentials(
        CanvasCredentials("https://caller.instructure.com", "caller-key")
    )
    try:
        client = dependencies.get_canvas_client()
    finally:
        reset_credentials(token)

    assert client.base_url == "https://caller.instructure.com"
    assert client.authorization_header == "Bearer caller-key"


def test_server_settings_are_used_without_request_credentials(monkeypatch):
    """Without caller credentials, the environment is used."""
    monkeypatch.setenv("CANVAS_BASE_URL", "https://server.instructure.com")
    monkeypatch.setenv("CANVAS_API_KEY", "server-key")

    client = dependencies.get_canvas_client()

    assert client.base_url == "https://server.instructure.com"


def test_missing_everything_is_a_configuration_error(monkeypatch):
    """Without headers and without settings, the client cannot be created."""
    monkeypatch.delenv("CANVAS_BASE_URL", raising=False)
    monkeypatch.delenv("CANVAS_API_KEY", raising=False)

    with pytest.raises(CanvasConfigError):
        dependencies.get_canvas_client()


def test_clients_are_reused_for_the_same_instance_and_key():
    """The same instance and key share one client."""
    first = dependencies.client_for("https://a.instructure.com", "k")
    second = dependencies.client_for("https://a.instructure.com", "k")

    assert first is second
