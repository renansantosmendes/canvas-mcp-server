"""HTTP client for the Canvas REST API."""

import re
from collections.abc import Mapping
from typing import Any

import httpx

from canvas_mcp.canvas.errors import CanvasAPIError, CanvasConnectionError

REQUEST_TIMEOUT_SECONDS = 30.0
ERROR_DETAIL_MAX_CHARS = 200
NEXT_PAGE_PATTERN = re.compile(r'<([^>]+)>;\s*rel="next"')


class CanvasClient:
    """Send authenticated requests to one Canvas instance.

    Parameters
    ----------
    base_url : str
        Base URL of the Canvas instance, without a trailing slash.
    token : str
        Canvas API access token, sent as a bearer token.
    transport : httpx.BaseTransport | None
        Optional transport, used by the tests to avoid real network calls.

    Example
    -------
    >>> client = CanvasClient("https://canvas.example.com", "token")
    >>> client.get_one("/api/v1/users/self")  # doctest: +SKIP
    """

    def __init__(
        self,
        base_url: str,
        token: str,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        """Create the HTTP client bound to the Canvas instance.

        Parameters
        ----------
        base_url : str
            Base URL of the Canvas instance.
        token : str
            Canvas API access token.
        transport : httpx.BaseTransport | None
            Optional transport, used by the tests.
        """
        self._http = httpx.Client(
            base_url=base_url.rstrip("/"),
            headers={"Authorization": f"Bearer {token}"},
            timeout=REQUEST_TIMEOUT_SECONDS,
            transport=transport,
        )

    def get_one(
        self,
        path: str,
        params: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send a GET request that returns a single object.

        Parameters
        ----------
        path : str
            Path of the endpoint, starting with ``/api/v1``.
        params : Mapping[str, Any] | None
            Query string parameters. None values are left out.

        Returns
        -------
        dict[str, Any]
            Decoded JSON object.

        Raises
        ------
        CanvasAPIError
            When Canvas answers with an error status.
        CanvasConnectionError
            When Canvas cannot be reached.
        """
        payload = self._send("GET", path, params=_drop_none(params))
        if not isinstance(payload, dict):
            raise CanvasAPIError(200, "unexpected response shape")
        return payload

    def get_all(
        self,
        path: str,
        params: Mapping[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Send a GET request and follow every page of a list.

        Parameters
        ----------
        path : str
            Path of the endpoint, starting with ``/api/v1``.
        params : Mapping[str, Any] | None
            Query string parameters for the first page.

        Returns
        -------
        list[dict[str, Any]]
            Items of all the pages, in order.

        Raises
        ------
        CanvasAPIError
            When Canvas answers with an error status on any page.
        CanvasConnectionError
            When Canvas cannot be reached.
        """
        items: list[dict[str, Any]] = []
        url = path
        query = _drop_none(params)
        while url:
            response = self._request("GET", url, params=query)
            page = response.json()
            if not isinstance(page, list):
                raise CanvasAPIError(200, "expected a list of items")
            items.extend(page)
            url = _next_page_url(response)
            query = None
        return items

    def post(
        self,
        path: str,
        form: Mapping[str, str],
    ) -> dict[str, Any]:
        """Send a POST request with form fields and return the created object.

        Parameters
        ----------
        path : str
            Path of the endpoint, starting with ``/api/v1``.
        form : Mapping[str, str]
            Form fields, using the bracket names Canvas expects, such as
            ``module[name]``.

        Returns
        -------
        dict[str, Any]
            Decoded JSON object returned by Canvas.

        Raises
        ------
        CanvasAPIError
            When Canvas answers with an error status.
        CanvasConnectionError
            When Canvas cannot be reached.
        """
        payload = self._send("POST", path, data=dict(form))
        if not isinstance(payload, dict):
            raise CanvasAPIError(200, "unexpected response shape")
        return payload

    def _send(
        self,
        method: str,
        path: str,
        params: Mapping[str, Any] | None = None,
        data: Mapping[str, str] | None = None,
    ) -> Any:
        """Send one request and decode its JSON body.

        Parameters
        ----------
        method : str
            HTTP method, ``GET`` or ``POST``.
        path : str
            Path or absolute URL of the endpoint.
        params : Mapping[str, Any] | None
            Query string parameters.
        data : Mapping[str, str] | None
            Form fields.

        Returns
        -------
        Any
            Decoded JSON body.
        """
        response = self._request(method, path, params=params, data=data)
        return response.json()

    def _request(
        self,
        method: str,
        path: str,
        params: Mapping[str, Any] | None = None,
        data: Mapping[str, str] | None = None,
    ) -> httpx.Response:
        """Send one request and check its status.

        Parameters
        ----------
        method : str
            HTTP method, ``GET`` or ``POST``.
        path : str
            Path or absolute URL of the endpoint.
        params : Mapping[str, Any] | None
            Query string parameters.
        data : Mapping[str, str] | None
            Form fields.

        Returns
        -------
        httpx.Response
            Successful response.

        Raises
        ------
        CanvasAPIError
            When Canvas answers with an error status.
        CanvasConnectionError
            When Canvas cannot be reached.
        """
        try:
            response = self._http.request(
                method,
                path,
                params=params,
                data=data,
            )
        except httpx.HTTPError as error:
            raise CanvasConnectionError(
                f"Canvas could not be reached ({type(error).__name__})."
            ) from error
        if response.status_code >= 400:
            raise CanvasAPIError(
                response.status_code,
                _error_detail(response),
            )
        return response


def _drop_none(params: Mapping[str, Any] | None) -> dict[str, Any] | None:
    """Remove the query parameters whose value is None.

    Parameters
    ----------
    params : Mapping[str, Any] | None
        Query parameters, possibly with None values.

    Returns
    -------
    dict[str, Any] | None
        Parameters without the None entries, or None when there are none.
    """
    if not params:
        return None
    return {key: value for key, value in params.items() if value is not None}


def _next_page_url(response: httpx.Response) -> str | None:
    """Find the URL of the next page in the Link header.

    Parameters
    ----------
    response : httpx.Response
        Response of a list request.

    Returns
    -------
    str | None
        Absolute URL of the next page, or None on the last page.
    """
    link_header = response.headers.get("Link", "")
    match = NEXT_PAGE_PATTERN.search(link_header)
    return match.group(1) if match else None


def _error_detail(response: httpx.Response) -> str:
    """Build a short description of an error response.

    Parameters
    ----------
    response : httpx.Response
        Response with an error status.

    Returns
    -------
    str
        Canvas error message, or the start of the raw body. Never includes
        the request headers.
    """
    try:
        body = response.json()
    except ValueError:
        body = None
    if isinstance(body, dict) and body.get("errors"):
        return str(body["errors"])[:ERROR_DETAIL_MAX_CHARS]
    return response.text[:ERROR_DETAIL_MAX_CHARS]
