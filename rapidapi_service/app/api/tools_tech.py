"""
Free standalone Tech Stack Checker page — see app/ui/tech_tool_templates.py for
the full rationale. Both routes mirror the /demo/extract and
/tools/api/security-check pattern: same-origin, no RapidAPI key required, gated
only by the shared per-IP rate limiter, excluded from the OpenAPI schema since
neither is a documented API contract.
"""
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, ORJSONResponse

from app.extraction.pipeline import fetch_and_extract_raw
from app.extraction.profiles import PROFILE_TECH
from app.ratelimit.limiter import check_ip_rate_limit
from app.ui.tech_tool_templates import render_tech_tool

router = APIRouter(include_in_schema=False)

DEFAULT_CHECK_URL = "https://wordpress.org"


@router.get("/tech-stack-checker", response_class=HTMLResponse)
async def tech_tool_page(request: Request):
    nonce = getattr(request.state, "csp_nonce", "")
    try:
        data = await fetch_and_extract_raw(DEFAULT_CHECK_URL, None, profile=PROFILE_TECH)
    except Exception:
        data = None
    return render_tech_tool(nonce, data)


@router.get("/tools/api/tech-check", dependencies=[Depends(check_ip_rate_limit)])
async def tech_check_action(
    url: str = Query(..., description="Target URL for the free tech stack checker tool"),
):
    data = await fetch_and_extract_raw(url, None, profile=PROFILE_TECH)
    return ORJSONResponse(
        {
            "url": data["url"],
            "final_url": data["final_url"],
            "status_code": data["status_code"],
            "execution_time_ms": data["execution_time_ms"],
            "detected_technologies": data.get("detected_technologies", []),
            "technology_details": data.get("technology_details", []),
        }
    )
