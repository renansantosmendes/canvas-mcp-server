"""Tests for restoring the original path of requests rewritten by Vercel."""

import importlib.util
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from canvas_mcp.vercel import (
    RestoreOriginalPathMiddleware,
    restore_original_path,
)


def build_app():
    """Build an app with the path middleware and one route to check.

    Returns
    -------
    FastAPI
        Application under test.
    """
    app = FastAPI()

    @app.get("/mcp")
    def echo():
        """Answer with a fixed marker, proving routing used the restored path.

        Returns
        -------
        dict[str, str]
            Fixed marker.
        """
        return {"route": "mcp"}

    app.add_middleware(RestoreOriginalPathMiddleware)
    return app


def test_rewritten_request_is_routed_to_the_original_path():
    """A request rewritten to the function path reaches the original route."""
    client = TestClient(build_app())

    response = client.get("/api/index.py", params={"__vercel_path": "mcp"})

    assert response.status_code == 200
    assert response.json() == {"route": "mcp"}


def test_requests_without_the_parameter_are_unchanged():
    """A normal request keeps its path and query string."""
    client = TestClient(build_app())

    response = client.get("/mcp", params={"x": "1"})

    assert response.status_code == 200


def test_restore_keeps_other_query_parameters():
    """Only the Vercel parameter is removed from the query string."""
    scope = {
        "path": "/api/index.py",
        "query_string": b"__vercel_path=mcp&q=abc",
    }

    restored = restore_original_path(scope)

    assert restored["path"] == "/mcp"
    assert restored["query_string"] == b"q=abc"


def test_restore_accepts_nested_paths():
    """Nested paths keep their slashes."""
    scope = {"path": "/api/index.py", "query_string": b"__vercel_path=a/b/c"}

    assert restore_original_path(scope)["path"] == "/a/b/c"


def test_vercel_entry_serves_mcp_through_the_rewritten_url():
    """The real entry point answers MCP at the URL that Vercel produces."""
    entry = Path(__file__).resolve().parent.parent / "api" / "index.py"
    spec = importlib.util.spec_from_file_location("vercel_entry", entry)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    headers = {"Accept": "application/json, text/event-stream"}
    body = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "test", "version": "0"},
        },
    }
    with TestClient(module.app) as client:
        response = client.post(
            "/api/index.py",
            params={"__vercel_path": "mcp"},
            headers=headers,
            json=body,
        )

    assert response.status_code == 200
    assert "protocolVersion" in response.text
