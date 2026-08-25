"""
Free standalone Security Headers Checker page — see app/ui/security_tool_templates.py
for the full rationale. Both routes here mirror the /demo/extract pattern
(app/api/demo.py): same-origin, no RapidAPI key required, gated only by the
shared per-IP rate limiter, excluded from the OpenAPI schema since neither
is a documented API contract.
"""
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, ORJSONResponse

from app.extraction.pipeline import fetch_and_extract_raw
from app.extraction.profiles import PROFILE_SECURITY
from app.ratelimit.limiter import check_ip_rate_limit
from app.ui.embed_widget_templates import render_embed_widget
from app.ui.security_tool_templates import render_security_tool

router = APIRouter(include_in_schema=False)

DEFAULT_CHECK_URL = "https://github.com"


@router.get("/security-headers-checker", response_class=HTMLResponse)
async def security_tool_page(request: Request):
    nonce = getattr(request.state, "csp_nonce", "")
    try:
        data = await fetch_and_extract_raw(DEFAULT_CHECK_URL, None, profile=PROFILE_SECURITY)
    except Exception:
        data = None
    return render_security_tool(nonce, data)


@router.get("/embed/security-headers-checker", response_class=HTMLResponse)
async def security_tool_embed(request: Request):
    nonce = getattr(request.state, "csp_nonce", "")
    return render_embed_widget(nonce)


@router.get("/tools/api/security-check", dependencies=[Depends(check_ip_rate_limit)])
async def security_check_action(
    url: str = Query(..., description="Target URL for the free security headers checker tool"),
):
    data = await fetch_and_extract_raw(url, None, profile=PROFILE_SECURITY)
    return ORJSONResponse(
        {
            "url": data["url"],
            "final_url": data["final_url"],
            "status_code": data["status_code"],
            "execution_time_ms": data["execution_time_ms"],
            "security_score_percentage": data["security_score_percentage"],
            "security_headers": data["security_headers"],
            "security_header_grades": data.get("security_header_grades", {}),
            "security_header_explanations": data.get("security_header_explanations", {}),
        }
    )
