import json

import pytest
import responses
from webmetadata_extractor.client import DEFAULT_BASE_URL

from langchain_webmetadata_extractor import (
    WebContactsTool,
    WebMarkdownTool,
    WebMetadataExtractTool,
    WebSEOAuditTool,
    get_tools,
)


@responses.activate
def test_extract_tool_run_returns_json_string():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/extract",
        json={"title": "GitHub"},
        status=200,
    )

    tool = WebMetadataExtractTool(api_key="fake-key")
    result = tool._run("https://github.com")

    assert json.loads(result) == {"title": "GitHub"}
    assert responses.calls[0].request.headers["X-RapidAPI-Key"] == "fake-key"


@responses.activate
def test_markdown_tool_hits_markdown_endpoint():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/markdown",
        json={"markdown_content": "# Hello"},
        status=200,
    )

    tool = WebMarkdownTool(api_key="fake-key")
    result = tool._run("https://example.com")

    assert json.loads(result) == {"markdown_content": "# Hello"}


@responses.activate
def test_contacts_tool_returns_error_payload_on_api_error_instead_of_raising():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/contacts",
        json={"detail": "Invalid URL"},
        status=400,
    )

    tool = WebContactsTool(api_key="fake-key")
    result = tool._run("not-a-url")

    parsed = json.loads(result)
    assert parsed["error"] is True
    assert parsed["status_code"] == 400


@responses.activate
def test_seo_audit_tool_reads_env_var_when_no_api_key_passed(monkeypatch):
    monkeypatch.setenv("WEBMETADATA_API_KEY", "env-key")
    responses.add(responses.GET, f"{DEFAULT_BASE_URL}/api/v1/seo-audit", json={"seo_score_percentage": 91.7}, status=200)

    tool = WebSEOAuditTool()
    tool._run("https://example.com")

    assert responses.calls[0].request.headers["X-RapidAPI-Key"] == "env-key"


def test_get_tools_returns_all_four_with_shared_key():
    tools = get_tools(api_key="shared-key")
    assert {t.name for t in tools} == {
        "web_metadata_extract",
        "web_markdown_reader",
        "web_contacts_extract",
        "web_seo_audit",
    }
    assert all(t.api_key == "shared-key" for t in tools)


@pytest.mark.asyncio
async def test_arun_dispatches_to_the_configured_client_method(monkeypatch):
    calls = {}

    class FakeAsyncClient:
        def __init__(self, api_key=None):
            calls["api_key"] = api_key

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc_info):
            return False

        async def extract(self, url):
            calls["url"] = url
            return {"title": "async result"}

    monkeypatch.setattr("langchain_webmetadata_extractor.tools.AsyncWebMetadataClient", FakeAsyncClient)

    tool = WebMetadataExtractTool(api_key="fake-key")
    result = await tool._arun("https://example.com")

    assert json.loads(result) == {"title": "async result"}
    assert calls == {"api_key": "fake-key", "url": "https://example.com"}
