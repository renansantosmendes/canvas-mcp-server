"""Tests for the settings read from the environment."""

import pytest

from canvas_mcp.config import CanvasConfigError, load_settings

BASE_URL = "https://canvas.example.com"


def test_load_settings_reads_the_key_and_the_base_url():
    """The key and the base URL are read, without a trailing slash."""
    settings = load_settings(
        {"CANVAS_API_KEY": "abc", "CANVAS_BASE_URL": f"{BASE_URL}/"}
    )

    assert settings.token == "abc"
    assert settings.base_url == BASE_URL


@pytest.mark.parametrize(
    "environ",
    [
        {"CANVAS_BASE_URL": BASE_URL},
        {"CANVAS_API_KEY": "   ", "CANVAS_BASE_URL": BASE_URL},
    ],
)
def test_load_settings_requires_a_key(environ):
    """A missing or blank key is rejected."""
    with pytest.raises(CanvasConfigError, match="CANVAS_API_KEY"):
        load_settings(environ)


@pytest.mark.parametrize(
    "environ",
    [
        {"CANVAS_API_KEY": "abc"},
        {"CANVAS_API_KEY": "abc", "CANVAS_BASE_URL": "  "},
    ],
)
def test_load_settings_requires_a_base_url(environ):
    """There is no default instance: a missing base URL is rejected."""
    with pytest.raises(CanvasConfigError, match="CANVAS_BASE_URL"):
        load_settings(environ)
