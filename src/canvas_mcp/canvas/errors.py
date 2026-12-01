"""Errors raised when the Canvas API cannot answer a request."""


class CanvasError(Exception):
    """Base class of every failure in the Canvas client."""


class CanvasAPIError(CanvasError):
    """The Canvas API answered with an error status.

    Parameters
    ----------
    status_code : int
        HTTP status returned by Canvas, such as 401, 403 or 404.
    detail : str
        Short, readable description of the problem. It never contains the
        token.
    """

    def __init__(
        self,
        status_code: int,
        detail: str,
    ) -> None:
        """Store the status and the readable detail of the failure.

        Parameters
        ----------
        status_code : int
            HTTP status returned by Canvas.
        detail : str
            Short description of the problem.
        """
        super().__init__(f"Canvas returned HTTP {status_code}: {detail}")
        self.status_code = status_code
        self.detail = detail


class CanvasConnectionError(CanvasError):
    """The Canvas API could not be reached, for example because of a timeout."""
