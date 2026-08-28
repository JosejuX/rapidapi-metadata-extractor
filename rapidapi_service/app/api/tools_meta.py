"""Free standalone Meta Tag & Open Graph Checker page — see
app/ui/meta_tool_templates.py. Same-origin, no RapidAPI key, per-IP rate limited
only, excluded from the schema. Uses the lightweight head-only fetch.
"""
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, ORJSONResponse

from app.extraction.pipeline import fetch_and_extract_raw
from app.extraction.profiles import PROFILE_LINK_PREVIEW
from app.ratelimit.limiter import check_ip_rate_limit
from app.ui.meta_tool_templates import render_meta_tool

router = APIRouter(include_in_schema=False)

DEFAULT_CHECK_URL = "https://github.com"


@router.get("/meta-tag-checker", response_class=HTMLResponse)
async def meta_tool_page(request: Request):
    nonce = getattr(request.state, "csp_nonce", "")
    try:
        data = await fetch_and_extract_raw(
            DEFAULT_CHECK_URL, None, head_only=True, profile=PROFILE_LINK_PREVIEW
        )
    except Exception:
        data = None
    return render_meta_tool(nonce, data)


@router.get("/tools/api/meta-check", dependencies=[Depends(check_ip_rate_limit)])
async def meta_check_action(
    url: str = Query(..., description="Target URL for the free meta tag & Open Graph checker tool"),
):
    data = await fetch_and_extract_raw(url, None, head_only=True, profile=PROFILE_LINK_PREVIEW)
    meta = data["metadata"]
    return ORJSONResponse(
        {
            "url": data["url"],
            "final_url": data["final_url"],
            "status_code": data["status_code"],
            "execution_time_ms": data["execution_time_ms"],
            "title": meta["title"],
            "description": meta["description"],
            "og_image": meta["og_image"],
            "favicon": meta["favicon"],
            "favicon_high_res": meta.get("favicon_high_res"),
            "site_name": meta["site_name"],
            "language": meta["language"],
        }
    )
