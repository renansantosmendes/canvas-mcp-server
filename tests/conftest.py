"""Shared fixtures for the Canvas tests."""

import httpx
import pytest

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.tools import common


@pytest.fixture
def use_canvas(monkeypatch):
    """Route every tool request to a mocked Canvas transport.

    Returns
    -------
    Callable[[Callable[[httpx.Request], httpx.Response]], CanvasClient]
        Function that installs a request handler and returns the client.
    """

    def install(handler):
        """Install the handler for the rest of the test.

        Parameters
        ----------
        handler : Callable[[httpx.Request], httpx.Response]
            Function that answers each request.

        Returns
        -------
        CanvasClient
            Client that the tools will use.
        """
        client = CanvasClient(
            "https://canvas.test",
            "tok",
            transport=httpx.MockTransport(handler),
        )
        monkeypatch.setattr(common, "get_canvas_client", lambda: client)
        return client

    return install
