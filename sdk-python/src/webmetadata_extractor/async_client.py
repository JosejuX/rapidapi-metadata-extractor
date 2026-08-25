from __future__ import annotations

from typing import Any

try:
    import httpx
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "AsyncWebMetadataClient requires httpx. Install it with: pip install webmetadata-extractor[async]"
    ) from exc

from .client import DEFAULT_BASE_URL, DEFAULT_RAPIDAPI_HOST, _clean
from .exceptions import WebMetadataAPIError


class AsyncWebMetadataClient:
    """Async client for the Web Metadata, OpenGraph & Contact Extractor API.

    Mirrors `WebMetadataClient` method-for-method; use this in async frameworks
    (FastAPI, LangChain/CrewAI async tools, asyncio agent loops) to avoid blocking
    the event loop on each HTTP call.
    """

    def __init__(
        self,
        api_key: str | None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        rapidapi_host: str = DEFAULT_RAPIDAPI_HOST,
        timeout: float = 30.0,
        client: "httpx.AsyncClient | None" = None,
    ):
        self.base_url = base_url.rstrip("/")
        headers = {"Accept": "application/json"}
        if api_key:
            headers["X-RapidAPI-Key"] = api_key
            headers["X-RapidAPI-Host"] = rapidapi_host
        self._client = client or httpx.AsyncClient(timeout=timeout)
        self._client.headers.update(headers)

    async def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        response = await self._client.get(f"{self.base_url}{path}", params=_clean(params))
        return self._parse(response)

    async def _post(self, path: str, json_body: dict[str, Any]) -> dict[str, Any]:
        response = await self._client.post(f"{self.base_url}{path}", json=json_body)
        return self._parse(response)

    @staticmethod
    def _parse(response: "httpx.Response") -> dict[str, Any]:
        try:
            body = response.json()
        except ValueError:
            body = response.text
        if response.is_error:
            raise WebMetadataAPIError(response.status_code, body)
        return body

    async def extract(self, url: str, *, fields: str | None = None, user_agent: str | None = None) -> dict[str, Any]:
        return await self._get("/api/v1/extract", {"url": url, "fields": fields, "user_agent": user_agent})

    async def link_preview(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        return await self._get("/api/v1/link-preview", {"url": url, "user_agent": user_agent})

    async def contacts(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        return await self._get("/api/v1/contacts", {"url": url, "user_agent": user_agent})

    async def tech_stack(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        return await self._get("/api/v1/tech-stack", {"url": url, "user_agent": user_agent})

    async def schema(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        return await self._get("/api/v1/schema", {"url": url, "user_agent": user_agent})

    async def security(
        self, url: str, *, include_tls_details: bool = False, user_agent: str | None = None
    ) -> dict[str, Any]:
        return await self._get(
            "/api/v1/security",
            {"url": url, "include_tls_details": include_tls_details, "user_agent": user_agent},
        )

    async def markdown(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        return await self._get("/api/v1/markdown", {"url": url, "user_agent": user_agent})

    async def seo_audit(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        return await self._get("/api/v1/seo-audit", {"url": url, "user_agent": user_agent})

    async def links(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        return await self._get("/api/v1/links", {"url": url, "user_agent": user_agent})

    async def batch(self, urls: list[str]) -> dict[str, Any]:
        return await self._post("/api/v1/batch", {"urls": urls})

    async def domain(self, url: str) -> dict[str, Any]:
        return await self._get("/api/v1/domain", {"url": url})

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "AsyncWebMetadataClient":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()
