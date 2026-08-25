from .client import WebMetadataClient
from .exceptions import WebMetadataAPIError, WebMetadataError

__all__ = ["WebMetadataClient", "WebMetadataAPIError", "WebMetadataError", "AsyncWebMetadataClient"]

__version__ = "0.1.0"


def __getattr__(name: str):
    # Lazy import so `httpx` is only required when the async client is actually used.
    if name == "AsyncWebMetadataClient":
        from .async_client import AsyncWebMetadataClient

        return AsyncWebMetadataClient
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
