import json

import httpx
import pytest

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.canvas.errors import CanvasAPIError, CanvasConnectionError

BASE = "https://canvas.test"


def make_client(handler):
    return CanvasClient(BASE, "tok-123", transport=httpx.MockTransport(handler))


def test_requests_carry_the_bearer_token():
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 1})

    make_client(handler).get_one("/api/v1/users/self")

    assert seen[0].headers["Authorization"] == "Bearer tok-123"


def test_get_all_follows_the_link_header_to_the_last_page():
    def handler(request):
        if "page=2" in str(request.url):
            return httpx.Response(200, json=[{"id": 2}])
        return httpx.Response(
            200,
            json=[{"id": 1}],
            headers={"Link": f'<{BASE}/api/v1/courses?page=2>; rel="next"'},
        )

    items = make_client(handler).get_all("/api/v1/courses", {"per_page": 1})

    assert [item["id"] for item in items] == [1, 2]


def test_get_all_drops_none_parameters():
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json=[])

    make_client(handler).get_all("/api/v1/courses", {"per_page": 100, "state": None})

    assert "state" not in str(seen[0].url)
    assert "per_page=100" in str(seen[0].url)


def test_post_sends_form_fields():
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 9})

    created = make_client(handler).post("/api/v1/courses/1/modules", {"module[name]": "teste"})

    assert created == {"id": 9}
    assert seen[0].method == "POST"
    assert b"module%5Bname%5D=teste" in seen[0].read() or b"module[name]=teste" in seen[0].read()


def test_error_status_raises_with_canvas_detail_and_no_token():
    def handler(request):
        return httpx.Response(403, json={"errors": [{"message": "not authorized"}]})

    with pytest.raises(CanvasAPIError) as error:
        make_client(handler).get_one("/api/v1/courses/1")

    assert error.value.status_code == 403
    assert "not authorized" in error.value.detail
    assert "tok-123" not in str(error.value)


def test_unreachable_canvas_raises_connection_error():
    def handler(request):
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(CanvasConnectionError):
        make_client(handler).get_one("/api/v1/courses/1")


def test_get_one_rejects_a_list_response():
    def handler(request):
        return httpx.Response(200, json=[{"id": 1}])

    with pytest.raises(CanvasAPIError):
        make_client(handler).get_one("/api/v1/courses/1")
