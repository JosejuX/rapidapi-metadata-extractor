"""Free standalone Email & Contact Finder page — see app/ui/contacts_tool_templates.py.
Same-origin, no RapidAPI key, per-IP rate limited only, excluded from the schema.
"""
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, ORJSONResponse

from app.extraction.pipeline import fetch_and_extract_raw
from app.extraction.profiles import PROFILE_CONTACTS
from app.ratelimit.limiter import check_ip_rate_limit
from app.ui.contacts_tool_templates import render_contacts_tool

router = APIRouter(include_in_schema=False)

DEFAULT_CHECK_URL = "https://www.eff.org/about/contact"


@router.get("/find-email-address", response_class=HTMLResponse)
async def contacts_tool_page(request: Request):
    nonce = getattr(request.state, "csp_nonce", "")
    try:
        data = await fetch_and_extract_raw(DEFAULT_CHECK_URL, None, profile=PROFILE_CONTACTS)
    except Exception:
        data = None
    return render_contacts_tool(nonce, data)


@router.get("/tools/api/contact-check", dependencies=[Depends(check_ip_rate_limit)])
async def contact_check_action(
    url: str = Query(..., description="Target URL for the free email & contact finder tool"),
):
    data = await fetch_and_extract_raw(url, None, profile=PROFILE_CONTACTS)
    contacts = data["contacts"]
    return ORJSONResponse(
        {
            "url": data["url"],
            "final_url": data["final_url"],
            "status_code": data["status_code"],
            "execution_time_ms": data["execution_time_ms"],
            "emails": contacts["emails"],
            "phones": contacts["phones"],
            "social_links": data["social_links"],
        }
    )
