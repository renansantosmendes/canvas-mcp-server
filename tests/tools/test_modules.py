"""Tests for the module tools."""

import httpx

from canvas_mcp.tools.modules import create_module, list_modules


def test_create_module_defaults_to_an_unpublished_draft(use_canvas):
    """Without published=True the module is sent as a draft."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(
            200, json={"id": 9, "name": "teste", "published": False}
        )

    use_canvas(handler)

    result = create_module(271855, "teste")

    assert seen[0].read() == (
        b"module%5Bname%5D=teste&module%5Bpublished%5D=false"
    )
    assert result["published"] is False


def test_create_module_publishes_only_when_asked(use_canvas):
    """published=True sends the module as published."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 9, "published": True})

    use_canvas(handler)

    create_module(271855, "Week", published=True)

    assert b"module%5Bpublished%5D=true" in seen[0].read()


def test_create_module_rejects_a_blank_name(use_canvas):
    """A blank name is refused before any request reaches Canvas."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={})

    use_canvas(handler)

    result = create_module(271855, "   ")

    assert "must not be empty" in result["error"]
    assert not seen


def test_list_modules_returns_summaries(use_canvas):
    """Each module is summarized with its item count."""
    use_canvas(
        lambda request: httpx.Response(
            200,
            json=[{"id": 1, "name": "M1", "position": 1, "items_count": 3}],
        )
    )

    result = list_modules(271855)

    assert result["total"] == 1
    assert result["items"] == [
        {
            "id": 1,
            "name": "M1",
            "position": 1,
            "published": None,
            "items_count": 3,
        }
    ]
