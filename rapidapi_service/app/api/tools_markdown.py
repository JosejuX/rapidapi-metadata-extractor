"""Free standalone URL to Markdown page — see app/ui/markdown_tool_templates.py.
Same-origin, no RapidAPI key, per-IP rate limited only, excluded from the schema.
"""
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, ORJSONResponse

from app.extraction.pipeline import fetch_and_extract_raw
from app.extraction.profiles import PROFILE_MARKDOWN
from app.ratelimit.limiter import check_ip_rate_limit
from app.ui.markdown_tool_templates import render_markdown_tool

router = APIRouter(include_in_schema=False)

DEFAULT_CHECK_URL = "https://en.wikipedia.org/wiki/Markdown"


@router.get("/url-to-markdown", response_class=HTMLResponse)
async def markdown_tool_page(request: Request):
    nonce = getattr(request.state, "csp_nonce", "")
    try:
        data = await fetch_and_extract_raw(DEFAULT_CHECK_URL, None, profile=PROFILE_MARKDOWN)
    except Exception:
        data = None
    return render_markdown_tool(nonce, data)


@router.get("/tools/api/markdown-check", dependencies=[Depends(check_ip_rate_limit)])
async def markdown_check_action(
    url: str = Query(..., description="Target URL for the free URL-to-Markdown tool"),
):
    data = await fetch_and_extract_raw(url, None, profile=PROFILE_MARKDOWN)
    meta = data["metadata"]
    return ORJSONResponse(
        {
            "url": data["url"],
            "final_url": data["final_url"],
            "status_code": data["status_code"],
            "execution_time_ms": data["execution_time_ms"],
            "title": meta["title"],
            "word_count": data["word_count"],
            "reading_time_minutes": data["reading_time_minutes"],
            "summary_snippet": meta.get("summary_snippet"),
            "top_keywords": meta.get("top_keywords", []),
            "markdown_content": data["markdown_content"],
        }
    )
