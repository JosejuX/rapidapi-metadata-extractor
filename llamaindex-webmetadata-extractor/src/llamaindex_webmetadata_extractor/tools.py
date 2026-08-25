from __future__ import annotations

import json
import os
from typing import Optional

from llama_index.core.tools import FunctionTool

from webmetadata_extractor import WebMetadataClient
from webmetadata_extractor.exceptions import WebMetadataAPIError


def _dumps(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False)


def _resolved_key(api_key: Optional[str]) -> Optional[str]:
    return api_key or os.environ.get("WEBMETADATA_API_KEY")


def _call(client_method: str, api_key: Optional[str], url: str) -> str:
    client = WebMetadataClient(api_key=_resolved_key(api_key))
    try:
        return _dumps(getattr(client, client_method)(url))
    except WebMetadataAPIError as exc:
        return _dumps({"error": True, "status_code": exc.status_code, "detail": exc.body})
    finally:
        client.close()


def web_metadata_extract_tool(api_key: Optional[str] = None) -> FunctionTool:
    """A FunctionTool that returns the full extraction payload for a URL."""

    def web_metadata_extract(url: str) -> str:
        """Extract the full structured web intelligence payload for a URL: SEO/OpenGraph
        metadata, public contact info, detected tech stack, Schema.org product data, a
        graded security-headers audit, and internal/external links."""
        return _call("extract", api_key, url)

    return FunctionTool.from_defaults(fn=web_metadata_extract, name="web_metadata_extract")


def web_contacts_tool(api_key: Optional[str] = None) -> FunctionTool:
    """A FunctionTool that returns public contact signals found on a URL."""

    def web_contacts_extract(url: str) -> str:
        """Find public contact signals on a URL: email addresses, phone numbers, and social
        media profile links present in the page's HTML. A raw signal for a lead-generation
        or outreach workflow, not verified company/people intelligence."""
        return _call("contacts", api_key, url)

    return FunctionTool.from_defaults(fn=web_contacts_extract, name="web_contacts_extract")


def web_seo_audit_tool(api_key: Optional[str] = None) -> FunctionTool:
    """A FunctionTool that runs a graded SEO audit on a URL."""

    def web_seo_audit(url: str) -> str:
        """Run a 14-point automated SEO audit on a URL: overall score, a list of warnings
        with severity and evidence, and readability metrics."""
        return _call("seo_audit", api_key, url)

    return FunctionTool.from_defaults(fn=web_seo_audit, name="web_seo_audit")


def get_tools(api_key: Optional[str] = None) -> list[FunctionTool]:
    """Convenience helper: build all three agent tools with a shared api_key.

    For loading page content into an index instead of an agent tool call, use
    `WebMarkdownReader` from this package instead.
    """
    return [
        web_metadata_extract_tool(api_key),
        web_contacts_tool(api_key),
        web_seo_audit_tool(api_key),
    ]
