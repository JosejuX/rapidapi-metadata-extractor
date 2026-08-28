"""
Route-level checks for the free standalone micro-tool pages
(/security-headers-checker, /tech-stack-checker) and their no-key action
endpoints. These pages exist for SEO/organic acquisition, so the tests assert
the crawlable essentials (canonical, title, server-rendered result) as well as
the live JSON contract the client script depends on.
"""
from unittest import mock

import httpx
from fastapi.testclient import TestClient

import app.fetcher.client as fetcher_client
from app.cache.l1 import cache as l1_cache
from app.extraction import pipeline
from app.main import app

FIXTURE_HTML = b"""<!DOCTYPE html>
<html lang="en"><head><title>Tool Fixture</title>
<meta name="description" content="Fixture page for tool-page tests.">
<meta name="generator" content="WordPress 6.4">
<link rel="stylesheet" href="/wp-content/themes/demo/style.css">
<script src="https://www.googletagmanager.com/gtm.js?id=GTM-XXXX"></script>
</head><body><h1>Tool Fixture</h1></body></html>"""


async def _fake_ssrf(url):
    return (url, "tool-fixture.ssrfcheck")


def _fixed_transport(body: bytes):
    class FixedTransport(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request):
            return httpx.Response(
                200,
                headers={
                    "content-type": "text/html",
                    "strict-transport-security": "max-age=31536000",
                },
                content=body,
            )

    return FixedTransport()


def _hit(path: str):
    l1_cache.clear()
    pipeline._raw_page_cache.clear()
    fetcher_client.http_client = httpx.AsyncClient(transport=_fixed_transport(FIXTURE_HTML))
    with mock.patch("app.fetcher.client.validate_url_ssrf", _fake_ssrf):
        client = TestClient(app)
        return client.get(path)


# --- Tech Stack Checker -----------------------------------------------------

def test_tech_stack_checker_page_renders_crawlable_html():
    res = _hit("/tech-stack-checker")
    assert res.status_code == 200
    body = res.text
    assert "<title>Free Tech Stack Checker" in body
    assert '<link rel="canonical" href="https://webmetadataextractor.com/tech-stack-checker">' in body
    # server-rendered default result must contain real detected tech, not just
    # an empty placeholder waiting on the client fetch
    assert "WordPress" in body
    assert 'id="techList"' in body


def test_tech_check_action_returns_live_contract():
    res = _hit("/tools/api/tech-check?url=https://tool-fixture.ssrfcheck/page")
    assert res.status_code == 200
    data = res.json()
    assert "WordPress" in data["detected_technologies"]
    assert isinstance(data["technology_details"], list)
    assert data["technology_details"]
    first = data["technology_details"][0]
    assert {"name", "confidence", "category"} <= set(first)


def test_tech_check_action_needs_no_rapidapi_key():
    # no X-RapidAPI-Proxy-Secret header supplied — must still succeed
    res = _hit("/tools/api/tech-check?url=https://tool-fixture.ssrfcheck/page")
    assert res.status_code == 200


# --- Security Headers Checker (previously untested) ------------------------

def test_security_headers_checker_page_renders_crawlable_html():
    res = _hit("/security-headers-checker")
    assert res.status_code == 200
    body = res.text
    assert "<title>Free Security Headers Checker" in body
    assert '<link rel="canonical" href="https://webmetadataextractor.com/security-headers-checker">' in body
    assert 'id="headerList"' in body


def test_security_check_action_returns_live_contract():
    res = _hit("/tools/api/security-check?url=https://tool-fixture.ssrfcheck/page")
    assert res.status_code == 200
    data = res.json()
    assert "security_score_percentage" in data
    assert isinstance(data["security_headers"], dict)
    assert isinstance(data["security_header_grades"], dict)


# --- Sitemap --------------------------------------------------------------

def test_sitemap_lists_both_tool_pages():
    res = _hit("/sitemap.xml")
    assert res.status_code == 200
    assert "/security-headers-checker" in res.text
    assert "/tech-stack-checker" in res.text
