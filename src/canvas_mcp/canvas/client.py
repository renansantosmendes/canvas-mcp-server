"""HTTP client for the Canvas REST API."""

import logging
import re
import time
from collections.abc import Mapping, Sequence
from typing import Any
from urllib.parse import urlencode, urlsplit

import httpx

from canvas_mcp.canvas.errors import CanvasAPIError, CanvasConnectionError

REQUEST_TIMEOUT_SECONDS = 30.0
ERROR_DETAIL_MAX_CHARS = 200
NEXT_PAGE_PATTERN = re.compile(r'<([^>]+)>;\s*rel="next"')
FORM_CONTENT_TYPE = "application/x-www-form-urlencoded"

FormFields = Mapping[str, str] | Sequence[tuple[str, str]]

LOGGER = logging.getLogger(__name__)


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

    @property
    def base_url(self) -> str:
        """Return the base URL of the Canvas instance.

        Returns
        -------
        str
            Base URL without a trailing slash.
        """
        return str(self._http.base_url).rstrip("/")

    @property
    def authorization_header(self) -> str:
        """Return the Authorization header sent with each request.

        Returns
        -------
        str
            Header value, such as ``Bearer <token>``.
        """
        return self._http.headers["Authorization"]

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
        form: FormFields,
    ) -> dict[str, Any]:
        """Send a POST request with form fields and return the created object.

        Parameters
        ----------
        path : str
            Path of the endpoint, starting with ``/api/v1``.
        form : FormFields
            Form fields, either a mapping or a list of ``(name, value)`` pairs.
            Pairs allow repeated names, such as ``question[answers][][text]``,
            which Canvas expects for lists.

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
        payload = self._send("POST", path, form=form)
        if not isinstance(payload, dict):
            raise CanvasAPIError(200, "unexpected response shape")
        return payload

    def _send(
        self,
        method: str,
        path: str,
        params: Mapping[str, Any] | None = None,
        form: FormFields | None = None,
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
        form : FormFields | None
            Form fields for POST requests.

        Returns
        -------
        Any
            Decoded JSON body.
        """
        response = self._request(method, path, params=params, form=form)
        return response.json()

    def _request(
        self,
        method: str,
        path: str,
        params: Mapping[str, Any] | None = None,
        form: FormFields | None = None,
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
        form : FormFields | None
            Form fields, encoded as ``application/x-www-form-urlencoded``.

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
        headers = {}
        content = None
        if form is not None:
            content = urlencode(_as_pairs(form))
            headers["Content-Type"] = FORM_CONTENT_TYPE
        loggable = urlsplit(path).path
        started = time.perf_counter()
        try:
            response = self._http.request(
                method,
                path,
                params=params,
                content=content,
                headers=headers,
            )
        except httpx.HTTPError as error:
            LOGGER.error(
                "Canvas %s %s could not be reached: %s",
                method,
                loggable,
                type(error).__name__,
            )
            raise CanvasConnectionError(
                f"Canvas could not be reached ({type(error).__name__})."
            ) from error
        elapsed_ms = (time.perf_counter() - started) * 1000
        LOGGER.info(
            "Canvas %s %s -> %d in %.0f ms",
            method,
            loggable,
            response.status_code,
            elapsed_ms,
        )
        if response.status_code >= 400:
            detail = _error_detail(response)
            LOGGER.warning(
                "Canvas %s %s failed with HTTP %d",
                method,
                loggable,
                response.status_code,
            )
            LOGGER.debug("Canvas error detail: %s", detail)
            raise CanvasAPIError(response.status_code, detail)
        return response


def _as_pairs(form: FormFields) -> list[tuple[str, str]]:
    """Convert form fields into a list of name and value pairs.

    Parameters
    ----------
    form : FormFields
        Mapping or sequence of pairs.

    Returns
    -------
    list[tuple[str, str]]
        Pairs in the order they will be encoded.
    """
    if isinstance(form, Mapping):
        return list(form.items())
    return list(form)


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
