from __future__ import annotations

from typing import Any


class WebMetadataError(Exception):
    """Base exception for all errors raised by this client."""


class WebMetadataAPIError(WebMetadataError):
    """Raised when the API returns a non-2xx response.

    Attributes:
        status_code: HTTP status code returned by the API.
        body: Parsed JSON body of the error response, if available.
    """

    def __init__(self, status_code: int, body: Any, message: str | None = None):
        self.status_code = status_code
        self.body = body
        detail = None
        if isinstance(body, dict):
            detail = body.get("detail") or body.get("error")
        super().__init__(message or f"API request failed with status {status_code}: {detail or body}")
