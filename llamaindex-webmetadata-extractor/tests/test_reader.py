import responses
from webmetadata_extractor.client import DEFAULT_BASE_URL

from llamaindex_webmetadata_extractor import WebMarkdownReader


@responses.activate
def test_load_data_returns_one_document_per_url():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/markdown",
        json={
            "url": "https://example.com",
            "final_url": "https://example.com",
            "title": "Example",
            "word_count": 42,
            "reading_time_minutes": 0.3,
            "summary_snippet": "An example page.",
            "top_keywords": ["example"],
            "markdown_content": "# Example\n\nHello world.",
        },
        status=200,
    )

    reader = WebMarkdownReader(api_key="fake-key")
    docs = reader.load_data(["https://example.com"])

    assert len(docs) == 1
    assert docs[0].text == "# Example\n\nHello world."
    assert docs[0].metadata["title"] == "Example"
    assert docs[0].metadata["source_url"] == "https://example.com"
    assert docs[0].metadata["word_count"] == 42


@responses.activate
def test_load_data_skips_failed_urls_by_default():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/markdown",
        json={"detail": "could not fetch"},
        status=502,
    )

    reader = WebMarkdownReader(api_key="fake-key")
    docs = reader.load_data(["https://broken.example.com"])

    assert docs == []


@responses.activate
def test_load_data_raises_when_skip_errors_is_false():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/markdown",
        json={"detail": "could not fetch"},
        status=502,
    )

    reader = WebMarkdownReader(api_key="fake-key", skip_errors=False)

    try:
        reader.load_data(["https://broken.example.com"])
        assert False, "expected WebMetadataAPIError to propagate"
    except Exception as exc:
        assert "502" in str(exc)


@responses.activate
def test_load_data_reads_env_var_when_no_api_key_passed(monkeypatch):
    monkeypatch.setenv("WEBMETADATA_API_KEY", "env-key")
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/markdown",
        json={"markdown_content": "hi"},
        status=200,
    )

    reader = WebMarkdownReader()
    reader.load_data(["https://example.com"])

    assert responses.calls[0].request.headers["X-RapidAPI-Key"] == "env-key"
