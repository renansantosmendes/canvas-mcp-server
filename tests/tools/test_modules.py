"""Tests for the module tools."""

import httpx

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.tools import modules
from canvas_mcp.tools.modules import create_module, list_modules


def use_client(monkeypatch, handler):
    """Point the module tools to a client with a mocked transport.

    Parameters
    ----------
    monkeypatch : pytest.MonkeyPatch
        Fixture used to replace the shared client.
    handler : Callable[[httpx.Request], httpx.Response]
        Function that answers each request.
    """
    client = CanvasClient(
        "https://canvas.test",
        "tok",
        transport=httpx.MockTransport(handler),
    )
    monkeypatch.setattr(modules, "get_canvas_client", lambda: client)


def test_create_module_defaults_to_an_unpublished_draft(monkeypatch):
    """Without published=True the module is sent as a draft."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(
            200, json={"id": 9, "name": "teste", "published": False}
        )

    use_client(monkeypatch, handler)

    result = create_module(271855, "teste")

    assert seen[0].read() == (
        b"module%5Bname%5D=teste&module%5Bpublished%5D=false"
    )
    assert result["published"] is False


def test_create_module_publishes_only_when_asked(monkeypatch):
    """published=True sends the module as published."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 9, "published": True})

    use_client(monkeypatch, handler)

    create_module(271855, "Week", published=True)

    assert b"module%5Bpublished%5D=true" in seen[0].read()


def test_create_module_rejects_a_blank_name(monkeypatch):
    """A blank name is refused before any request reaches Canvas."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={})

    use_client(monkeypatch, handler)

    result = create_module(271855, "   ")

    assert "must not be empty" in result["error"]
    assert not seen


def test_list_modules_returns_summaries(monkeypatch):
    """Each module is summarized with its item count."""
    use_client(
        monkeypatch,
        lambda request: httpx.Response(
            200,
            json=[{"id": 1, "name": "M1", "position": 1, "items_count": 3}],
        ),
    )

    result = list_modules(271855)

    assert result == [
        {
            "id": 1,
            "name": "M1",
            "position": 1,
            "published": None,
            "items_count": 3,
        }
    ]
