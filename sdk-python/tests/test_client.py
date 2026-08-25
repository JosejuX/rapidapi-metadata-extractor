import pytest
import responses

from webmetadata_extractor import WebMetadataAPIError, WebMetadataClient
from webmetadata_extractor.client import DEFAULT_BASE_URL


@responses.activate
def test_extract_sends_rapidapi_headers_and_returns_json():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/extract",
        json={"title": "GitHub", "url": "https://github.com"},
        status=200,
    )

    client = WebMetadataClient(api_key="fake-key")
    result = client.extract("https://github.com")

    assert result == {"title": "GitHub", "url": "https://github.com"}
    sent = responses.calls[0].request
    assert sent.headers["X-RapidAPI-Key"] == "fake-key"
    assert "url=https" in sent.url


@responses.activate
def test_extract_omits_none_params():
    responses.add(responses.GET, f"{DEFAULT_BASE_URL}/api/v1/extract", json={}, status=200)

    client = WebMetadataClient(api_key="fake-key")
    client.extract("https://github.com")

    sent_url = responses.calls[0].request.url
    assert "fields=" not in sent_url
    assert "user_agent=" not in sent_url


@responses.activate
def test_non_2xx_raises_api_error_with_status_and_body():
    responses.add(
        responses.GET,
        f"{DEFAULT_BASE_URL}/api/v1/security",
        json={"detail": "Invalid URL"},
        status=400,
    )

    client = WebMetadataClient(api_key="fake-key")
    with pytest.raises(WebMetadataAPIError) as excinfo:
        client.security("not-a-url")

    assert excinfo.value.status_code == 400
    assert excinfo.value.body == {"detail": "Invalid URL"}


@responses.activate
def test_batch_posts_json_body():
    responses.add(
        responses.POST,
        f"{DEFAULT_BASE_URL}/api/v1/batch",
        json={"results": []},
        status=200,
    )

    client = WebMetadataClient(api_key="fake-key")
    client.batch(["https://a.com", "https://b.com"])

    import json

    sent_body = json.loads(responses.calls[0].request.body)
    assert sent_body == {"urls": ["https://a.com", "https://b.com"]}


@responses.activate
def test_security_includes_tls_flag_only_when_requested():
    responses.add(responses.GET, f"{DEFAULT_BASE_URL}/api/v1/security", json={}, status=200)

    client = WebMetadataClient(api_key="fake-key")
    client.security("https://github.com", include_tls_details=True)

    assert "include_tls_details=True" in responses.calls[0].request.url


def test_self_hosted_mode_skips_rapidapi_headers():
    client = WebMetadataClient(api_key=None, base_url="http://localhost:8000")
    assert "X-RapidAPI-Key" not in client._session.headers
    assert client.base_url == "http://localhost:8000"
