from __future__ import annotations

from typing import Any

import requests

from .exceptions import WebMetadataAPIError

DEFAULT_BASE_URL = "https://web-metadata-and-contact-extractor.p.rapidapi.com"
DEFAULT_RAPIDAPI_HOST = "web-metadata-and-contact-extractor.p.rapidapi.com"


def _clean(params: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in params.items() if v is not None}


class WebMetadataClient:
    """Synchronous client for the Web Metadata, OpenGraph & Contact Extractor API.

    By default this talks to the API through the RapidAPI gateway, so `api_key`
    must be a RapidAPI key (found on your RapidAPI app's Security tab). If you're
    self-hosting the open-source backend instead, pass `base_url` pointing at
    your own deployment and `api_key=None`.
    """

    def __init__(
        self,
        api_key: str | None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        rapidapi_host: str = DEFAULT_RAPIDAPI_HOST,
        timeout: float = 30.0,
        session: requests.Session | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session = session or requests.Session()
        headers = {"Accept": "application/json"}
        if api_key:
            headers["X-RapidAPI-Key"] = api_key
            headers["X-RapidAPI-Host"] = rapidapi_host
        self._session.headers.update(headers)

    def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        response = self._session.get(f"{self.base_url}{path}", params=_clean(params), timeout=self.timeout)
        return self._parse(response)

    def _post(self, path: str, json_body: dict[str, Any]) -> dict[str, Any]:
        response = self._session.post(f"{self.base_url}{path}", json=json_body, timeout=self.timeout)
        return self._parse(response)

    @staticmethod
    def _parse(response: requests.Response) -> dict[str, Any]:
        try:
            body = response.json()
        except ValueError:
            body = response.text
        if not response.ok:
            raise WebMetadataAPIError(response.status_code, body)
        return body

    def extract(self, url: str, *, fields: str | None = None, user_agent: str | None = None) -> dict[str, Any]:
        """Full payload: SEO, contacts, social, tech stack, schema, security, AI markdown, links, product data."""
        return self._get("/api/v1/extract", {"url": url, "fields": fields, "user_agent": user_agent})

    def link_preview(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        """Social link preview card: title, description, OG image, favicon, site name, language."""
        return self._get("/api/v1/link-preview", {"url": url, "user_agent": user_agent})

    def contacts(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        """Public emails, phone numbers, and social profiles found on the page."""
        return self._get("/api/v1/contacts", {"url": url, "user_agent": user_agent})

    def tech_stack(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        """Framework/CMS detection with confidence scores (40+ technology signatures)."""
        return self._get("/api/v1/tech-stack", {"url": url, "user_agent": user_agent})

    def schema(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        """Schema.org JSON-LD parser: product prices, articles, events, organizations."""
        return self._get("/api/v1/schema", {"url": url, "user_agent": user_agent})

    def security(
        self, url: str, *, include_tls_details: bool = False, user_agent: str | None = None
    ) -> dict[str, Any]:
        """Graded security-headers audit (HSTS, CSP, X-Frame-Options, etc.) with a percentage score."""
        return self._get(
            "/api/v1/security",
            {"url": url, "include_tls_details": include_tls_details, "user_agent": user_agent},
        )

    def markdown(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        """Clean, AI/LLM-ready Markdown of the page's main article content."""
        return self._get("/api/v1/markdown", {"url": url, "user_agent": user_agent})

    def seo_audit(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        """14-point SEO diagnostic with a warnings list, per-check severity, and readability metrics."""
        return self._get("/api/v1/seo-audit", {"url": url, "user_agent": user_agent})

    def links(self, url: str, *, user_agent: str | None = None) -> dict[str, Any]:
        """Internal vs. external hyperlink classification (up to 100 links per page)."""
        return self._get("/api/v1/links", {"url": url, "user_agent": user_agent})

    def batch(self, urls: list[str]) -> dict[str, Any]:
        """Lightweight link-preview extraction over up to 10 URLs in a single request."""
        return self._post("/api/v1/batch", {"urls": urls})

    def domain(self, url: str) -> dict[str, Any]:
        """DNS (A/AAAA/MX/NS/TXT) and WHOIS intelligence for the target's hostname. No page fetch."""
        return self._get("/api/v1/domain", {"url": url})

    def close(self) -> None:
        self._session.close()

    def __enter__(self) -> "WebMetadataClient":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()
