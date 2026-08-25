from __future__ import annotations

import json
import os
from typing import Optional, Type

from langchain_core.tools import BaseTool
from pydantic import BaseModel, ConfigDict, Field

from webmetadata_extractor import AsyncWebMetadataClient, WebMetadataClient
from webmetadata_extractor.exceptions import WebMetadataAPIError


class _UrlInput(BaseModel):
    url: str = Field(description="The fully-qualified URL to fetch and analyze, e.g. https://example.com")


def _dumps(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False)


def _error_payload(exc: WebMetadataAPIError) -> str:
    return _dumps({"error": True, "status_code": exc.status_code, "detail": exc.body})


class _BaseWebMetadataTool(BaseTool):
    """Shared config and dispatch logic for all tools in this package.

    Subclasses only need to set `name`, `description`, and `client_method` (the
    method name on `WebMetadataClient`/`AsyncWebMetadataClient` to call with `url`).
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)
    args_schema: Type[BaseModel] = _UrlInput
    client_method: str = ""
    api_key: Optional[str] = Field(
        default=None,
        exclude=True,
        description="RapidAPI key. If omitted, reads WEBMETADATA_API_KEY from the environment.",
    )

    def _resolved_key(self) -> Optional[str]:
        return self.api_key or os.environ.get("WEBMETADATA_API_KEY")

    def _run(self, url: str) -> str:
        client = WebMetadataClient(api_key=self._resolved_key())
        try:
            return _dumps(getattr(client, self.client_method)(url))
        except WebMetadataAPIError as exc:
            return _error_payload(exc)
        finally:
            client.close()

    async def _arun(self, url: str) -> str:
        async with AsyncWebMetadataClient(api_key=self._resolved_key()) as client:
            try:
                return _dumps(await getattr(client, self.client_method)(url))
            except WebMetadataAPIError as exc:
                return _error_payload(exc)


class WebMetadataExtractTool(_BaseWebMetadataTool):
    """Full extraction: SEO/OpenGraph metadata, contacts, tech stack, schema.org, security, links."""

    name: str = "web_metadata_extract"
    description: str = (
        "Extract the full structured web intelligence payload for a URL: SEO/OpenGraph metadata, "
        "public contact info (emails/phones/social links), detected tech stack, Schema.org product data, "
        "a graded security-headers audit, and internal/external links. Use this when you need a broad "
        "picture of a page rather than one specific facet. Input is a single URL."
    )
    client_method: str = "extract"


class WebMarkdownTool(_BaseWebMetadataTool):
    """Clean, AI/LLM-ready Markdown of a page's main content — for RAG ingestion pipelines."""

    name: str = "web_markdown_reader"
    description: str = (
        "Fetch a URL and return its main article content as clean, LLM-ready Markdown (boilerplate, nav, "
        "and ads stripped). Use this to ingest web pages into a RAG pipeline or to let an agent read a "
        "page's actual content. Input is a single URL."
    )
    client_method: str = "markdown"


class WebContactsTool(_BaseWebMetadataTool):
    """Public contact discovery (emails, phone numbers, social links) — a raw signal for lead-gen agents."""

    name: str = "web_contacts_extract"
    description: str = (
        "Find public contact signals on a URL: email addresses, phone numbers, and social media profile "
        "links present in the page's HTML. This is a raw signal for a lead-generation or outreach workflow, "
        "not verified company/people intelligence. Input is a single URL."
    )
    client_method: str = "contacts"


class WebSEOAuditTool(_BaseWebMetadataTool):
    """14-point automated SEO diagnostic with a warnings list and readability metrics."""

    name: str = "web_seo_audit"
    description: str = (
        "Run a 14-point automated SEO audit on a URL: overall score, a list of warnings with severity and "
        "evidence, and readability metrics (heading structure, sentence/paragraph counts). Use this when "
        "asked to review, grade, or diagnose a page's SEO. Input is a single URL."
    )
    client_method: str = "seo_audit"


def get_tools(api_key: Optional[str] = None) -> list[BaseTool]:
    """Convenience helper: instantiate all four tools with a shared api_key, ready to hand to an agent."""
    return [
        WebMetadataExtractTool(api_key=api_key),
        WebMarkdownTool(api_key=api_key),
        WebContactsTool(api_key=api_key),
        WebSEOAuditTool(api_key=api_key),
    ]
