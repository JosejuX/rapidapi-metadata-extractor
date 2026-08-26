"""Command-line interface for webmetadata-extractor.

    web-inspect example.com --security
    web-inspect example.com --markdown > article.md
    web-inspect example.com --seo --json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from .client import DEFAULT_BASE_URL, WebMetadataClient
from .exceptions import WebMetadataAPIError

COMMANDS = {
    "extract": lambda c, url, **kw: c.extract(url, **kw),
    "seo": lambda c, url, **kw: c.seo_audit(url, **kw),
    "security": lambda c, url, **kw: c.security(url, **kw),
    "tech-stack": lambda c, url, **kw: c.tech_stack(url, **kw),
    "contacts": lambda c, url, **kw: c.contacts(url, **kw),
    "markdown": lambda c, url, **kw: c.markdown(url, **kw),
    "links": lambda c, url, **kw: c.links(url, **kw),
    "schema": lambda c, url, **kw: c.schema(url, **kw),
    "domain": lambda c, url, **kw: c.domain(url),
    "link-preview": lambda c, url, **kw: c.link_preview(url, **kw),
}


def _normalize_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        return f"https://{url}"
    return url


def _print_security(data: dict) -> None:
    score = data.get("security_score_percentage", 0)
    print(f"Security score: {score}/100")
    for header, grade in (data.get("security_header_grades") or {}).items():
        print(f"  {header}: {grade}")


def _print_seo(data: dict) -> None:
    score = data.get("seo_score_percentage", 0)
    print(f"SEO score: {score}/100")
    for warning in data.get("warnings", []):
        print(f"  ! {warning}")


def _print_tech_stack(data: dict) -> None:
    techs = data.get("detected_technologies", [])
    if not techs:
        print("No technologies detected.")
        return
    for t in data.get("technology_details", []) or techs:
        if isinstance(t, dict):
            print(f"  {t['name']} ({t.get('category', '?')}, confidence {t.get('confidence', '?')})")
        else:
            print(f"  {t}")


def _print_contacts(data: dict) -> None:
    for email in data.get("emails", []):
        print(f"  email: {email}")
    for phone in data.get("phones", []):
        print(f"  phone: {phone}")
    for platform, link in (data.get("social_links") or {}).items():
        if link:
            print(f"  {platform}: {link}")


def _print_links(data: dict) -> None:
    for link in data.get("internal_links", []):
        print(f"  [internal] {link}")
    for link in data.get("external_links", []):
        print(f"  [external] {link}")


def _print_domain(data: dict) -> None:
    for record_type, values in (data.get("dns_records") or {}).items():
        if values:
            print(f"  {record_type}: {', '.join(values)}")
    whois = data.get("whois_info") or {}
    for key, value in whois.items():
        if value:
            print(f"  whois.{key}: {value}")


PRETTY_PRINTERS = {
    "security": _print_security,
    "seo": _print_seo,
    "tech-stack": _print_tech_stack,
    "contacts": _print_contacts,
    "links": _print_links,
    "domain": _print_domain,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="web-inspect",
        description="Inspect a URL's SEO, security headers, tech stack, contacts, and more from the terminal.",
    )
    parser.add_argument("url", help="URL to inspect (scheme optional, e.g. example.com)")
    group = parser.add_mutually_exclusive_group()
    for name in COMMANDS:
        flag = f"--{name}"
        group.add_argument(flag, dest="command", action="store_const", const=name)
    parser.set_defaults(command="extract")
    parser.add_argument("--key", default=os.environ.get("WEBMETADATA_API_KEY"), help="RapidAPI key (or set WEBMETADATA_API_KEY)")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("WEBMETADATA_BASE_URL", DEFAULT_BASE_URL),
        help="API base URL (defaults to the RapidAPI gateway; point at your own deployment if self-hosting)",
    )
    parser.add_argument("--json", action="store_true", help="print the full raw JSON response instead of a summary")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    url = _normalize_url(args.url)

    with WebMetadataClient(api_key=args.key, base_url=args.base_url) as client:
        try:
            data = COMMANDS[args.command](client, url)
        except WebMetadataAPIError as err:
            print(f"Error: {err}", file=sys.stderr)
            return 1

    if args.command == "markdown" and not args.json:
        print(data.get("markdown_content", ""))
        return 0

    if args.json or args.command not in PRETTY_PRINTERS:
        print(json.dumps(data, indent=2))
        return 0

    PRETTY_PRINTERS[args.command](data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
