"""Tests for the Canvas HTTP client."""

import httpx
import pytest

from canvas_mcp.canvas.client import CanvasClient
from canvas_mcp.canvas.errors import CanvasAPIError, CanvasConnectionError

BASE = "https://canvas.test"
TOKEN = "tok-123"


def make_client(handler):
    """Build a client whose HTTP calls go to the given handler.

    Parameters
    ----------
    handler : Callable[[httpx.Request], httpx.Response]
        Function that answers each request.

    Returns
    -------
    CanvasClient
        Client bound to the mocked transport.
    """
    return CanvasClient(BASE, TOKEN, transport=httpx.MockTransport(handler))


def test_requests_carry_the_bearer_token():
    """Every request sends the token in the Authorization header."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 1})

    make_client(handler).get_one("/api/v1/users/self")

    assert seen[0].headers["Authorization"] == f"Bearer {TOKEN}"


def test_get_all_follows_the_link_header_to_the_last_page():
    """Items of every page are returned, in order."""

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
    """Parameters with a None value are not sent."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json=[])

    make_client(handler).get_all(
        "/api/v1/courses", {"per_page": 100, "state": None}
    )

    assert str(seen[0].url.params) == "per_page=100"


def test_post_sends_the_form_fields():
    """The form fields are sent as an encoded body."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 9})

    created = make_client(handler).post(
        "/api/v1/courses/1/modules", {"module[name]": "teste"}
    )

    assert created == {"id": 9}
    assert seen[0].method == "POST"
    assert seen[0].read() == b"module%5Bname%5D=teste"


def test_error_status_raises_with_canvas_detail_and_no_token():
    """The error carries Canvas' message and never the token."""

    def handler(request):
        return httpx.Response(
            403, json={"errors": [{"message": "not authorized"}]}
        )

    with pytest.raises(CanvasAPIError) as error:
        make_client(handler).get_one("/api/v1/courses/1")

    assert error.value.status_code == 403
    assert "not authorized" in error.value.detail
    assert TOKEN not in str(error.value)


def test_unreachable_canvas_raises_connection_error():
    """A transport failure is reported as a connection error."""

    def handler(request):
        raise httpx.ConnectError("refused", request=request)

    with pytest.raises(CanvasConnectionError):
        make_client(handler).get_one("/api/v1/courses/1")


def test_get_one_rejects_a_list_response():
    """A list where an object was expected is reported as an error."""

    def handler(request):
        return httpx.Response(200, json=[{"id": 1}])

    with pytest.raises(CanvasAPIError):
        make_client(handler).get_one("/api/v1/courses/1")


def test_post_sends_repeated_fields_from_a_list_of_pairs():
    """Pairs allow repeated names, as Canvas quiz answers need."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 3})

    make_client(handler).post(
        "/api/v1/courses/1/quizzes/2/questions",
        [
            ("question[answers][][answer_text]", "A"),
            ("question[answers][][answer_text]", "B"),
        ],
    )

    assert seen[0].read() == (
        b"question%5Banswers%5D%5B%5D%5Banswer_text%5D=A"
        b"&question%5Banswers%5D%5B%5D%5Banswer_text%5D=B"
    )
