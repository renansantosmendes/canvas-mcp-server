import pytest

from canvas_mcp.config import CanvasConfigError, load_settings


def test_load_settings_reads_token_and_base_url():
    settings = load_settings({"CANVAS_API_KEY": "abc", "CANVAS_BASE_URL": "https://canvas.test/"})

    assert settings.token == "abc"
    assert settings.base_url == "https://canvas.test"


def test_load_settings_uses_the_default_base_url():
    assert load_settings({"CANVAS_API_KEY": "abc"}).base_url == "https://pucminas.instructure.com"


@pytest.mark.parametrize("environ", [{}, {"CANVAS_API_KEY": "   "}])
def test_load_settings_requires_a_token(environ):
    with pytest.raises(CanvasConfigError):
        load_settings(environ)
