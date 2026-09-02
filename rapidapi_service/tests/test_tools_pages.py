"""
Route-level checks for the free standalone micro-tool pages
(/security-headers-checker, /tech-stack-checker, /website-seo-audit,
/find-email-address, /url-to-markdown, /meta-tag-checker) and their no-key
action endpoints. These pages exist for SEO/organic acquisition, so the tests
assert the crawlable essentials (canonical, title, server-rendered result) as
well as the live JSON contract the client script depends on.
"""
from unittest import mock

import httpx
from fastapi.testclient import TestClient

import app.fetcher.client as fetcher_client
from app.cache.l1 import cache as l1_cache
from app.extraction import pipeline
from app.main import app

FIXTURE_HTML = b"""<!DOCTYPE html>
<html lang="en"><head><title>Tool Fixture Page - A Demo Site</title>
<meta name="description" content="A fixture page for the tool-page tests with a description of a reasonable length for SEO.">
<link rel="canonical" href="https://tool-fixture.ssrfcheck/">
<meta property="og:image" content="https://tool-fixture.ssrfcheck/og.png">
<meta property="og:site_name" content="Tool Fixture">
<meta name="twitter:card" content="summary">
<meta name="generator" content="WordPress 6.4">
<link rel="stylesheet" href="/wp-content/themes/demo/style.css">
<link rel="icon" href="/favicon.ico">
<script src="https://www.googletagmanager.com/gtm.js?id=GTM-XXXX"></script>
</head><body>
<h1>Tool Fixture</h1>
<p>Contact us at hello@tool-fixture.com or press@tool-fixture.com.</p>
<p><a href="https://twitter.com/toolfixture">Twitter</a> and <a href="https://www.linkedin.com/company/toolfixture">LinkedIn</a>.</p>
<p>This paragraph exists so the Markdown reader has some real body text to convert into clean output.</p>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"Tool Fixture Co"}</script>
</body></html>"""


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


def _hit_on_host(path: str, host: str):
    l1_cache.clear()
    pipeline._raw_page_cache.clear()
    fetcher_client.http_client = httpx.AsyncClient(transport=_fixed_transport(FIXTURE_HTML))
    with mock.patch("app.fetcher.client.validate_url_ssrf", _fake_ssrf):
        client = TestClient(app)
        return client.get(path, headers={"host": host}, follow_redirects=False)


FIX = "https://tool-fixture.ssrfcheck/page"


# --- page crawlability -----------------------------------------------------

def test_all_tool_pages_render_with_canonical_and_title():
    pages = {
        "/security-headers-checker": "Free Security Headers Checker",
        "/tech-stack-checker": "Free Tech Stack Checker",
        "/website-seo-audit": "Free Website SEO Audit",
        "/find-email-address": "Free Email &amp; Contact Finder",
        "/url-to-markdown": "Free URL to Markdown Converter",
        "/meta-tag-checker": "Free Meta Tag &amp; Open Graph Checker",
    }
    for path, title_frag in pages.items():
        res = _hit(path)
        assert res.status_code == 200, path
        body = res.text
        assert title_frag in body, path
        assert f'<link rel="canonical" href="https://webmetadataextractor.com{path}">' in body, path
        assert 'name="robots" content="index, follow"' in body, path
        # server-rendered result panel is present (not display:none) so a crawler
        # sees real content, not an empty shell
        assert 'id="results" style="display:block;"' in body, path


def test_tool_pages_cross_link_each_other():
    res = _hit("/tech-stack-checker")
    assert "/website-seo-audit" in res.text
    assert "/security-headers-checker" in res.text


def test_tech_and_markdown_pages_have_longform_content_and_faq():
    import json
    import re

    for path, must_contain in {
        "/tech-stack-checker": "Tech Stack Checker vs Wappalyzer vs BuiltWith",
        "/url-to-markdown": "Why convert a webpage to Markdown",
    }.items():
        body = _hit(path).text
        # visible long-form prose + FAQ accordion a crawler can read
        assert '<section class="prose">' in body, path
        assert must_contain in body, path
        assert '<section class="faq">' in body, path
        assert body.count("<details><summary>") >= 4, path
        # FAQPage structured data, valid JSON, non-empty
        blocks = re.findall(
            r'<script type="application/ld\+json"[^>]*>(.*?)</script>', body, re.DOTALL
        )
        faq_ld = [json.loads(b) for b in blocks]
        faq_ld = [d for d in faq_ld if d.get("@type") == "FAQPage"]
        assert len(faq_ld) == 1, path
        assert len(faq_ld[0]["mainEntity"]) >= 4, path
        assert faq_ld[0]["mainEntity"][0]["acceptedAnswer"]["text"], path


def test_legacy_onrender_host_301s_html_pages_but_not_api():
    client = TestClient(app)
    legacy = "rapidapi-metadata-extractor.onrender.com"
    for path in ("/", "/tech-stack-checker", "/url-to-markdown", "/meta-tag-checker"):
        res = client.get(path, headers={"host": legacy}, follow_redirects=False)
        assert res.status_code == 301, path
        assert res.headers["location"] == f"https://webmetadataextractor.com{path}", path
    # machine traffic on the legacy host is untouched
    for path in ("/tools/api/tech-check?url=" + FIX, "/health", "/sitemap.xml"):
        res = _hit_on_host(path, legacy)
        assert res.status_code == 200, path
    # the canonical domain (and the test host) serve normally
    assert _hit("/tech-stack-checker").status_code == 200


def test_server_rendered_result_keeps_the_ids_the_client_rerenders_into():
    # regression: the server-rendered #results content must carry the same
    # element ids that renderResult(data) targets, or the window.onload live
    # re-fetch throws on the first getElementById(...).firstChild
    checks = {
        "/website-seo-audit": ('id="scoreBanner"', 'id="checkList"'),
        "/tech-stack-checker": ('id="countBanner"', 'id="techList"'),
        "/find-email-address": ('id="countBanner"', 'id="findList"'),
        "/url-to-markdown": ('id="statRow"', 'id="mdContent"'),
        "/meta-tag-checker": ('id="previewCard"', 'id="tagList"'),
    }
    for path, ids in checks.items():
        body = _hit(path).text
        for id_attr in ids:
            assert id_attr in body, f"{path} missing {id_attr}"


# --- action endpoint contracts ------------------------------------------

def test_tech_check_action():
    data = _hit(f"/tools/api/tech-check?url={FIX}").json()
    assert "WordPress" in data["detected_technologies"]
    assert data["technology_details"]
    assert {"name", "confidence", "category"} <= set(data["technology_details"][0])


def test_seo_check_action():
    res = _hit(f"/tools/api/seo-check?url={FIX}")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data["seo_score_percentage"], (int, float))
    assert isinstance(data["checks"], list) and data["checks"]
    assert {"check", "passed", "severity"} <= set(data["checks"][0])


def test_contact_check_action():
    res = _hit(f"/tools/api/contact-check?url={FIX}")
    assert res.status_code == 200
    data = res.json()
    assert "hello@tool-fixture.com" in data["emails"]
    assert data["social_links"]["twitter"] == "https://twitter.com/toolfixture"


def test_markdown_check_action():
    res = _hit(f"/tools/api/markdown-check?url={FIX}")
    assert res.status_code == 200
    data = res.json()
    assert "Tool Fixture" in (data["title"] or "")
    assert "Tool Fixture" in data["markdown_content"]
    assert isinstance(data["word_count"], (int, float))


def test_meta_check_action():
    res = _hit(f"/tools/api/meta-check?url={FIX}")
    assert res.status_code == 200
    data = res.json()
    assert data["title"] == "Tool Fixture Page - A Demo Site"
    assert data["og_image"] == "https://tool-fixture.ssrfcheck/og.png"
    assert data["site_name"] == "Tool Fixture"
    assert data["language"] == "en"


def test_security_check_action():
    res = _hit(f"/tools/api/security-check?url={FIX}")
    assert res.status_code == 200
    data = res.json()
    assert "security_score_percentage" in data
    assert isinstance(data["security_header_grades"], dict)


def test_tool_actions_need_no_rapidapi_key():
    # none of these send X-RapidAPI-Proxy-Secret — all must still 200
    for path in (
        "tech-check", "seo-check", "contact-check", "markdown-check",
        "meta-check", "security-check",
    ):
        res = _hit(f"/tools/api/{path}?url={FIX}")
        assert res.status_code == 200, path


# --- sitemap -------------------------------------------------------------

XSS_HTML = b"""<!DOCTYPE html>
<html lang="en"><head><title>pwn &lt;script&gt;alert(1)&lt;/script&gt; "&gt;</title>
<meta name="description" content='desc "&gt;&lt;img src=x onerror=alert(1)&gt;'>
<meta property="og:image" content="javascript:alert(1)">
<meta property="og:site_name" content='&lt;svg onload=alert(1)&gt;'>
</head><body>
<h1>x "&gt;&lt;script&gt;alert(1)&lt;/script&gt;</h1>
<p>mail "&gt;&lt;script&gt;@evil.example plus real@ok-fixture.com here.</p>
</body></html>"""


def _hit_xss(path: str):
    l1_cache.clear()
    pipeline._raw_page_cache.clear()
    fetcher_client.http_client = httpx.AsyncClient(transport=_fixed_transport(XSS_HTML))
    with mock.patch("app.fetcher.client.validate_url_ssrf", _fake_ssrf):
        return TestClient(app).get(path)


def test_scraped_content_is_escaped_in_server_rendered_pages():
    for path in ("/website-seo-audit", "/find-email-address", "/url-to-markdown", "/meta-tag-checker"):
        body = _hit_xss(path).text
        assert "<script>alert(1)</script>" not in body, path
        assert "<img src=x onerror=alert(1)>" not in body, path
        assert "<svg onload=alert(1)>" not in body, path
        # javascript: scheme from a scraped og:image must never become a live href/src
        assert 'href="javascript:' not in body, path
        assert 'src="javascript:' not in body, path


def test_sitemap_lists_every_tool_page():
    body = _hit("/sitemap.xml").text
    for path in (
        "/security-headers-checker", "/tech-stack-checker", "/website-seo-audit",
        "/find-email-address", "/url-to-markdown", "/meta-tag-checker",
    ):
        assert path in body, path
