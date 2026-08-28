"""Free standalone Website SEO Audit page — see app/ui/seo_tool_templates.py.
Same-origin, no RapidAPI key, per-IP rate limited only, excluded from the schema.
"""
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, ORJSONResponse

from app.extraction.pipeline import fetch_and_extract_raw
from app.extraction.profiles import PROFILE_SEO
from app.ratelimit.limiter import check_ip_rate_limit
from app.ui.seo_tool_templates import render_seo_tool

router = APIRouter(include_in_schema=False)

DEFAULT_CHECK_URL = "https://stripe.com"


@router.get("/website-seo-audit", response_class=HTMLResponse)
async def seo_tool_page(request: Request):
    nonce = getattr(request.state, "csp_nonce", "")
    try:
        data = await fetch_and_extract_raw(DEFAULT_CHECK_URL, None, profile=PROFILE_SEO)
    except Exception:
        data = None
    return render_seo_tool(nonce, data)


@router.get("/tools/api/seo-check", dependencies=[Depends(check_ip_rate_limit)])
async def seo_check_action(
    url: str = Query(..., description="Target URL for the free SEO audit tool"),
):
    data = await fetch_and_extract_raw(url, None, profile=PROFILE_SEO)
    return ORJSONResponse(
        {
            "url": data["url"],
            "final_url": data["final_url"],
            "status_code": data["status_code"],
            "execution_time_ms": data["execution_time_ms"],
            "seo_score_percentage": data["seo_score_percentage"],
            "passed_checks": data.get("seo_passed_checks", []),
            "warnings": data.get("seo_warnings", []),
            "checks": data.get("seo_checks", []),
            "readability": data.get("readability"),
        }
    )
