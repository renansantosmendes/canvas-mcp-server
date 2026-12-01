import json

import httpx

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.tools import modules
from canvas_mcp.tools.modules import create_module, list_modules


def use_client(monkeypatch, handler):
    client = CanvasClient("https://canvas.test", "tok", transport=httpx.MockTransport(handler))
    monkeypatch.setattr(modules, "get_canvas_client", lambda: client)


def test_create_module_defaults_to_an_unpublished_draft(monkeypatch):
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 9, "name": "teste", "published": False})

    use_client(monkeypatch, handler)

    result = create_module(271855, "teste")

    body = seen[0].read().decode()
    assert "module%5Bpublished%5D=false" in body or "module[published]=false" in body
    assert result["published"] is False


def test_create_module_publishes_only_when_asked(monkeypatch):
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 9, "name": "Week", "published": True})

    use_client(monkeypatch, handler)

    create_module(271855, "Week", published=True)

    assert "true" in seen[0].read().decode()


def test_create_module_rejects_an_empty_name_without_calling_canvas(monkeypatch):
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={})

    use_client(monkeypatch, handler)

    result = create_module(271855, "   ")

    assert "must not be empty" in result["error"]
    assert seen == []


def test_list_modules_returns_summaries(monkeypatch):
    use_client(monkeypatch, lambda request: httpx.Response(200, json=[{"id": 1, "name": "M1", "position": 1, "items_count": 3}]))

    result = list_modules(271855)

    assert result == [{"id": 1, "name": "M1", "position": 1, "published": None, "items_count": 3}]
