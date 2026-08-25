import json

import responses
from webmetadata_extractor.client import DEFAULT_BASE_URL

from llamaindex_webmetadata_extractor import get_tools, web_contacts_tool, web_metadata_extract_tool, web_seo_audit_tool


@responses.activate
def test_web_metadata_extract_tool_returns_json_string():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/extract",
        json={"title": "GitHub"},
        status=200,
    )

    tool = web_metadata_extract_tool(api_key="fake-key")
    result = tool.call(url="https://github.com")

    assert json.loads(str(result)) == {"title": "GitHub"}
    assert responses.calls[0].request.headers["X-RapidAPI-Key"] == "fake-key"


@responses.activate
def test_web_contacts_tool_returns_error_payload_on_api_error_instead_of_raising():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/contacts",
        json={"detail": "Invalid URL"},
        status=400,
    )

    tool = web_contacts_tool(api_key="fake-key")
    result = json.loads(str(tool.call(url="not-a-url")))

    assert result["error"] is True
    assert result["status_code"] == 400


@responses.activate
def test_web_seo_audit_tool_reads_env_var_when_no_api_key_passed(monkeypatch):
    monkeypatch.setenv("WEBMETADATA_API_KEY", "env-key")
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/seo-audit",
        json={"seo_score_percentage": 91.7},
        status=200,
    )

    tool = web_seo_audit_tool()
    tool.call(url="https://example.com")

    assert responses.calls[0].request.headers["X-RapidAPI-Key"] == "env-key"


def test_get_tools_returns_all_three_with_shared_key():
    tools = get_tools(api_key="shared-key")
    names = {t.metadata.name for t in tools}
    assert names == {"web_metadata_extract", "web_contacts_extract", "web_seo_audit"}
