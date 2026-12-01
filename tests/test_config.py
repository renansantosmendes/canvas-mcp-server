"""Tests for the settings read from the environment."""

import pytest

from canvas_mcp.config import CanvasConfigError, load_settings


def test_load_settings_reads_the_key_and_the_base_url():
    """The key and the base URL are read, without a trailing slash."""
    settings = load_settings(
        {"CANVAS_API_KEY": "abc", "CANVAS_BASE_URL": "https://canvas.test/"}
    )

    assert settings.token == "abc"
    assert settings.base_url == "https://canvas.test"


def test_load_settings_uses_the_default_base_url():
    """Without CANVAS_BASE_URL the PUC Minas instance is used."""
    settings = load_settings({"CANVAS_API_KEY": "abc"})

    assert settings.base_url == "https://pucminas.instructure.com"


@pytest.mark.parametrize("environ", [{}, {"CANVAS_API_KEY": "   "}])
def test_load_settings_requires_a_key(environ):
    """A missing or blank key is rejected."""
    with pytest.raises(CanvasConfigError):
        load_settings(environ)
