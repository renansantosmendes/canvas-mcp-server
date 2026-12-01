"""Tests for the server logs and for keeping the API key out of them."""

import logging

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from canvas_mcp.logging_setup import configure_logging
from canvas_mcp.middleware import canvas_credentials_middleware
from canvas_mcp.tools import courses

SECRET = "super-secret-canvas-key-123"


@pytest.fixture(autouse=True)
def propagate_package_logs():
    """Let the package logs reach pytest's capture handler during each test.

    Yields
    ------
    None
        Control returns to the test; propagation is restored afterwards.
    """
    package_logger = logging.getLogger("canvas_mcp")
    original = package_logger.propagate
    package_logger.propagate = True
    yield
    package_logger.propagate = original


def test_log_level_comes_from_the_environment():
    """LOG_LEVEL selects the level, and unknown names fall back to INFO."""
    assert configure_logging({"LOG_LEVEL": "debug"}) == logging.DEBUG
    assert configure_logging({"LOG_LEVEL": "nonsense"}) == logging.INFO
    assert configure_logging({}) == logging.INFO


def test_http_library_logs_are_kept_at_warning():
    """Request URLs with query strings are not logged by default."""
    configure_logging({})

    assert logging.getLogger("httpx").level == logging.WARNING


def test_tool_call_logs_its_name_and_outcome_without_the_key(
    use_canvas,
    caplog,
):
    """The tool, the endpoint, the status and the timing are logged."""
    use_canvas(lambda request: httpx.Response(200, json=[{"id": 1}]))
    caplog.set_level(logging.DEBUG, logger="canvas_mcp")

    courses.list_courses()

    messages = [record.getMessage() for record in caplog.records]
    assert any(
        "Canvas GET /api/v1/courses -> 200" in message for message in messages
    )
    assert any(
        "Tool list_courses completed" in message for message in messages
    )
    assert all("tok" not in message.split() for message in messages)


def test_failures_are_logged_without_the_key(use_canvas, caplog):
    """A failed Canvas call is logged as a warning, without credentials."""
    use_canvas(lambda request: httpx.Response(401, json={"errors": "invalid"}))
    caplog.set_level(logging.DEBUG, logger="canvas_mcp")

    courses.get_course(7)

    warnings = [
        record.getMessage()
        for record in caplog.records
        if record.levelno == logging.WARNING
    ]
    assert any("HTTP 401" in message for message in warnings)
    assert all("tok" not in message.split() for message in warnings)


def test_no_log_record_contains_the_api_key(use_canvas, caplog):
    """Across a full request, the API key never reaches any log record."""
    app = FastAPI()
    app.middleware("http")(canvas_credentials_middleware)

    @app.get("/probe")
    def probe():
        """Call Canvas with the caller's credentials.

        Returns
        -------
        dict[str, Any]
            Result of the tool call.
        """
        return courses.list_courses()

    use_canvas(lambda request: httpx.Response(200, json=[]))
    caplog.set_level(logging.DEBUG, logger="canvas_mcp")

    response = TestClient(app).get(
        "/probe",
        headers={
            "X-Canvas-Base-URL": "https://pucminas.instructure.com",
            "X-Canvas-API-Key": SECRET,
        },
    )

    assert response.status_code == 200
    assert caplog.records
    assert all(SECRET not in record.getMessage() for record in caplog.records)


def test_refused_headers_are_logged_without_the_key(caplog):
    """An invalid base URL is logged as a refusal, without the key."""
    app = FastAPI()
    app.middleware("http")(canvas_credentials_middleware)

    @app.get("/probe")
    def probe():
        """Answer a request that should never reach this handler.

        Returns
        -------
        dict[str, str]
            A fixed answer.
        """
        return {"ok": "yes"}

    caplog.set_level(logging.DEBUG, logger="canvas_mcp")

    response = TestClient(app).get(
        "/probe",
        headers={
            "X-Canvas-Base-URL": "https://evil.example.com",
            "X-Canvas-API-Key": SECRET,
        },
    )

    assert response.status_code == 400
    refusals = [
        record.getMessage()
        for record in caplog.records
        if "Refused" in record.getMessage()
    ]
    assert refusals
    assert all(SECRET not in message for message in refusals)
