"""
Application entrypoint — thin wiring only (Plan section 2: split the monolith
into modules without changing behavior). All actual logic lives in the
config / core / security / fetcher / cache / ratelimit / extraction / models /
api / ui packages; this file just assembles the FastAPI app from them.
"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from fastapi.staticfiles import StaticFiles

from app import config
from app.api import (
    batch,
    contacts,
    demo,
    domain,
    extract,
    health,
    links,
    markdown,
    metadata,
    observability,
    schema,
    security,
    seo,
    tech_stack,
    tools_contacts,
    tools_markdown,
    tools_meta,
    tools_security,
    tools_seo,
    tools_tech,
    ui,
)
from app.core.errors import AppError, app_error_handler
from app.core.tracing import add_request_id
from app.lifecycle import lifespan
from app.security.response_headers import add_security_headers

app = FastAPI(
    title="Web Metadata & Contact Extractor API",
    description=(
        "Ultra-fast, enterprise REST API: Extended Metadata, Anti-SSRF Shield, "
        "Async Redis Rate Limiter (auto-reconnect + health observability), "
        "Multi-Worker Gunicorn, Favicon HD Engine, NLP Summary, HTTP/2, ORJSON."
    ),
    version=config.APP_VERSION,
    default_response_class=ORJSONResponse,
    lifespan=lifespan
)

# CORS: allow_credentials=False for security (API Key / Header Auth, no cookies).
# Origins default to "*" (see app.config.ALLOWED_ORIGINS docstring) but are
# configurable via ALLOWED_ORIGINS for self-hosted deployments that want to
# restrict to known frontends.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# §32/40: X-Request-ID middleware — generate or preserve an inbound request ID
# for end-to-end tracing across logs, responses and monitoring.
app.middleware("http")(add_request_id)

# §69: baseline security response headers (CSP, HSTS, X-Frame-Options, etc.)
# on every response, API and UI alike.
app.middleware("http")(add_security_headers)

# 301 the crawlable HTML pages from the pre-domain onrender.com host onto the
# canonical webmetadataextractor.com domain so Google consolidates ranking
# signals on one origin. Machine traffic (API / health / MCP / tool actions)
# on that host is left untouched — see app.api.ui.LEGACY_REDIRECT_PATHS.
app.middleware("http")(ui.legacy_host_redirect)

# §34: structured error model — additive "error" object alongside the
# existing "detail" string; status codes and "detail" are unchanged for v1.
app.add_exception_handler(AppError, app_error_handler)

# Branding assets (favicon, og:image) served same-origin rather than from an
# external CDN — a live request during testing hit a transient 503 from
# raw.githubusercontent.com, which would otherwise mean the favicon
# silently disappears (or a social preview breaks) whenever GitHub's CDN
# hiccups, for a single ~70KB file that's cheap to just ship in the image.
_ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
app.mount("/assets", StaticFiles(directory=_ASSETS_DIR), name="assets")

app.include_router(ui.router)
app.include_router(demo.router)
app.include_router(tools_security.router)
app.include_router(tools_tech.router)
app.include_router(tools_seo.router)
app.include_router(tools_contacts.router)
app.include_router(tools_markdown.router)
app.include_router(tools_meta.router)
app.include_router(health.router)
app.include_router(observability.router)
app.include_router(extract.router)
app.include_router(metadata.router)
app.include_router(contacts.router)
app.include_router(tech_stack.router)
app.include_router(schema.router)
app.include_router(security.router)
app.include_router(markdown.router)
app.include_router(seo.router)
app.include_router(links.router)
app.include_router(batch.router)
app.include_router(domain.router)
