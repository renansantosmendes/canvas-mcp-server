"""Shared fixtures for the Canvas tests."""

import httpx
import pytest

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.tools import common
from canvas_mcp.tools.common import DEFAULT_LIMIT, paginate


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


@pytest.fixture
def check_read_tool(use_canvas):
    """Check that a read tool sends a GET to its endpoint and returns the data.

    Returns
    -------
    Callable[..., None]
        Function that runs the tool and asserts on the request and the result.
    """

    def check(tool, arguments, path, payload):
        """Run one read tool against a mocked response and assert on it.

        Parameters
        ----------
        tool : Callable[..., Any]
            Read tool to run.
        arguments : dict[str, Any]
            Keyword arguments for the tool.
        path : str
            Endpoint the tool must call.
        payload : Any
            JSON body the mocked Canvas returns.
        """
        seen = []

        def handler(request):
            """Record the request and answer with the payload.

            Parameters
            ----------
            request : httpx.Request
                Request sent by the tool.

            Returns
            -------
            httpx.Response
                Successful response with the payload.
            """
            seen.append(request)
            return httpx.Response(200, json=payload)

        use_canvas(handler)
        result = tool(**arguments)
        expected = payload
        if isinstance(payload, list):
            expected = paginate(payload, DEFAULT_LIMIT, 0)
        assert result == expected
        assert seen[0].method == "GET"
        assert seen[0].url.path == path

    return check
