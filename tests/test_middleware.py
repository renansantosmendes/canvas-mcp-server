"""Tests for the middleware that sets the caller's Canvas credentials."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from canvas_mcp.middleware import canvas_credentials_middleware
from canvas_mcp.request_context import current_credentials

HEADERS = {
    "X-Canvas-Base-URL": "https://pucminas.instructure.com",
    "X-Canvas-API-Key": "secret-key",
}


def build_probe_app():
    """Build a small app that reports the credentials it sees.

    Returns
    -------
    FastAPI
        Application with the credentials middleware and one probe route.
    """
    app = FastAPI()
    app.middleware("http")(canvas_credentials_middleware)

    @app.get("/probe")
    def probe():
        """Report the base URL seen by this request, never the key.

        Returns
        -------
        dict[str, str | None]
            Base URL of the current credentials, or None.
        """
        credentials = current_credentials()
        return {"base_url": credentials.base_url if credentials else None}

    return app


def test_headers_are_visible_to_the_handler_of_the_request():
    """The handler sees the credentials sent in the headers."""
    client = TestClient(build_probe_app())

    response = client.get("/probe", headers=HEADERS)

    assert response.json() == {"base_url": "https://pucminas.instructure.com"}


def test_credentials_do_not_leak_to_the_next_request():
    """A request without headers does not see the previous credentials."""
    client = TestClient(build_probe_app())
    client.get("/probe", headers=HEADERS)

    response = client.get("/probe")

    assert response.json() == {"base_url": None}


def test_invalid_headers_are_refused_with_400_and_no_key_in_the_body():
    """A foreign host is refused before the handler runs."""
    client = TestClient(build_probe_app())
    headers = {**HEADERS, "X-Canvas-Base-URL": "https://evil.example.com"}

    response = client.get("/probe", headers=headers)

    assert response.status_code == 400
    assert "not an allowed" in response.json()["error"]
    assert "secret-key" not in response.text
