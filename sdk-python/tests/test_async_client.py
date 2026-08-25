import httpx
import pytest

from webmetadata_extractor import AsyncWebMetadataClient, WebMetadataAPIError


def _mock_transport(handler):
    return httpx.MockTransport(handler)


@pytest.mark.asyncio
async def test_extract_sends_rapidapi_headers_and_returns_json():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["headers"] = request.headers
        captured["url"] = str(request.url)
        return httpx.Response(200, json={"title": "GitHub"})

    async with httpx.AsyncClient(transport=_mock_transport(handler)) as http_client:
        client = AsyncWebMetadataClient(api_key="fake-key", client=http_client)
        result = await client.extract("https://github.com")

    assert result == {"title": "GitHub"}
    assert captured["headers"]["X-RapidAPI-Key"] == "fake-key"
    assert "url=https" in captured["url"]


@pytest.mark.asyncio
async def test_non_2xx_raises_api_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, json={"detail": "Invalid URL"})

    async with httpx.AsyncClient(transport=_mock_transport(handler)) as http_client:
        client = AsyncWebMetadataClient(api_key="fake-key", client=http_client)
        with pytest.raises(WebMetadataAPIError) as excinfo:
            await client.domain("not-a-url")

    assert excinfo.value.status_code == 400


@pytest.mark.asyncio
async def test_batch_posts_json_body():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["body"] = request.content
        return httpx.Response(200, json={"results": []})

    async with httpx.AsyncClient(transport=_mock_transport(handler)) as http_client:
        client = AsyncWebMetadataClient(api_key="fake-key", client=http_client)
        await client.batch(["https://a.com"])

    import json

    assert json.loads(captured["body"]) == {"urls": ["https://a.com"]}
