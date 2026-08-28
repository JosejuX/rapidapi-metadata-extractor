"""Free standalone "Email & Contact Finder" micro-tool — built on app.ui._tool_shell.

Targets organic queries like "find email address on website" / "extract emails
from a website" / "company contact finder". Backed by GET /tools/api/contact-check
(app/api/tools_contacts.py). Only surfaces contact signals that are already
public on the page — no guessing, no verification.
"""
from html import escape as _esc

from app.ui._tool_shell import ToolPage, is_safe_http_url, render_tool_page

_EXTRA_CSS = """
    .find-list { padding: 0.3rem 1.15rem 1.05rem; }
    .find-group { padding: 0.95rem 0; border-bottom: 1px solid var(--border); }
    .find-group:last-child { border-bottom: none; }
    .find-label { font-family: var(--mono); font-size: 0.72rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted-2); margin-bottom: 0.55rem; }
    .find-item { font-family: var(--mono); font-size: 0.9rem; padding: 0.4rem 0; overflow-wrap: anywhere; }
    .find-item a { color: var(--accent); text-decoration: none; }
    .find-item a:hover { text-decoration: underline; }
    .social-grid { display: flex; flex-wrap: wrap; gap: 0.5rem; }
    .social-pill { font-family: var(--mono); font-size: 0.8rem; background: var(--surface-2); border: 1px solid var(--border); border-radius: 999px; padding: 0.32rem 0.75rem; color: var(--accent); text-decoration: none; }
    .social-pill:hover { border-color: var(--accent); }
"""

_RENDER_JS = r"""
    const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    function group(label, node) {
        const g = document.createElement("div");
        g.className = "find-group";
        const l = document.createElement("div");
        l.className = "find-label";
        l.textContent = label;
        g.appendChild(l); g.appendChild(node);
        return g;
    }

    function itemList(values, asMailto) {
        const wrap = document.createElement("div");
        values.forEach((v) => {
            const row = document.createElement("div");
            row.className = "find-item";
            if (asMailto && EMAIL_RE.test(v)) {
                const a = document.createElement("a");
                a.textContent = v;
                a.href = "mailto:" + v;
                row.appendChild(a);
            } else {
                row.textContent = v;
            }
            wrap.appendChild(row);
        });
        return wrap;
    }

    function renderResult(data) {
        const banner = document.getElementById("countBanner");
        clearChildren(banner);
        const emails = data.emails || [];
        const phones = data.phones || [];
        const socials = Object.entries(data.social_links || {}).filter(([, v]) => v);

        const big = document.createElement("span");
        big.className = "big";
        big.textContent = String(emails.length);
        const head = document.createElement("span");
        head.className = "headline";
        head.textContent = emails.length === 1 ? "email address found" : "email addresses found";
        const cap = document.createElement("span");
        cap.className = "caption";
        cap.textContent = (emails.length === 0 && phones.length === 0 && socials.length === 0)
            ? "No public contact signals on this page."
            : `${phones.length} phone${phones.length === 1 ? "" : "s"} · ${socials.length} social profile${socials.length === 1 ? "" : "s"}`;
        banner.appendChild(big); banner.appendChild(head); banner.appendChild(cap);

        const list = document.getElementById("findList");
        clearChildren(list);

        if (!emails.length && !phones.length && !socials.length) {
            const note = document.createElement("div");
            note.className = "empty-note";
            note.textContent = "No public emails, phone numbers or social profiles were found in this page's HTML. Try a site's dedicated /contact or /about page.";
            list.appendChild(note);
            return;
        }
        if (emails.length) list.appendChild(group("Emails", itemList(emails, true)));
        if (phones.length) list.appendChild(group("Phone numbers", itemList(phones, false)));
        if (socials.length) {
            const grid = document.createElement("div");
            grid.className = "social-grid";
            socials.forEach(([platform, url]) => {
                const a = document.createElement("a");
                a.className = "social-pill";
                a.textContent = platform;
                if (isSafeHttpUrl(url)) a.setAttribute("href", url);
                a.target = "_blank";
                a.rel = "noopener noreferrer nofollow";
                grid.appendChild(a);
            });
            list.appendChild(group("Social profiles", grid));
        }
    }
"""

_EMAIL_SAFE_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789@._+-")


def _mailto_item(value: str) -> str:
    is_email = "@" in value and " " not in value and set(value) <= _EMAIL_SAFE_CHARS
    if is_email:
        return f'<div class="find-item"><a href="mailto:{_esc(value)}">{_esc(value)}</a></div>'
    return f'<div class="find-item">{_esc(value)}</div>'


def _results_inner(data: dict | None) -> str:
    if not data:
        return (
            '<div class="count-banner" id="countBanner"></div>'
            '<div class="find-list" id="findList"></div>'
        )
    emails = data.get("emails") or []
    phones = data.get("phones") or []
    socials = [(k, v) for k, v in (data.get("social_links") or {}).items() if v]

    caption = (
        "No public contact signals on this page."
        if not emails and not phones and not socials
        else f"{len(phones)} phone{'' if len(phones) == 1 else 's'} · "
        f"{len(socials)} social profile{'' if len(socials) == 1 else 's'}"
    )
    banner = (
        f'<span class="big">{len(emails)}</span>'
        f'<span class="headline">{"email address found" if len(emails) == 1 else "email addresses found"}</span>'
        f'<span class="caption">{_esc(caption)}</span>'
    )

    if not emails and not phones and not socials:
        body = (
            '<div class="empty-note">No public emails, phone numbers or social '
            "profiles were found in this page's HTML. Try a site's dedicated "
            "/contact or /about page.</div>"
        )
    else:
        parts = []
        if emails:
            parts.append(
                '<div class="find-group"><div class="find-label">Emails</div>'
                + "".join(_mailto_item(e) for e in emails)
                + "</div>"
            )
        if phones:
            parts.append(
                '<div class="find-group"><div class="find-label">Phone numbers</div>'
                + "".join(f'<div class="find-item">{_esc(str(p))}</div>' for p in phones)
                + "</div>"
            )
        if socials:
            pills = "".join(
                (
                    f'<a class="social-pill" href="{_esc(str(url))}" target="_blank" '
                    f'rel="noopener noreferrer nofollow">{_esc(str(platform))}</a>'
                    if is_safe_http_url(str(url))
                    else f'<span class="social-pill">{_esc(str(platform))}</span>'
                )
                for platform, url in socials
            )
            parts.append(
                '<div class="find-group"><div class="find-label">Social profiles</div>'
                f'<div class="social-grid">{pills}</div></div>'
            )
        body = "".join(parts)

    return (
        f'<div class="count-banner" id="countBanner">{banner}</div>'
        f'<div class="find-list" id="findList">{body}</div>'
    )


def build_page(demo_data: dict | None) -> ToolPage:
    page = ToolPage(
        path="/find-email-address",
        action_path="/tools/api/contact-check",
        title="Free Email & Contact Finder — Pull Public Emails From Any Website",
        description="Find the public email addresses, phone numbers and social profiles listed on any website, in one call. Surfaces only what's already public on the page — no guessing, no verification. No signup, no card.",
        jsonld_name="Free Email & Contact Finder",
        jsonld_category="BusinessApplication",
        h1_html='Find the <span class="accent">public contact info</span> on any site.',
        sub="Emails, phone numbers and official social profiles listed on a page — pulled in one call. It surfaces signals that are already public; it does not guess addresses or verify them.",
        demo_url="https://www.eff.org/about/contact",
        presets=[
            ("eff.org/about/contact", "https://www.eff.org/about/contact", "#e0893f"),
            ("fsf.org", "https://www.fsf.org", "#4fb08a"),
            ("python.org", "https://www.python.org", "#b481d9"),
        ],
        loading_text="Scanning the page for contact signals…",
        cta_text="Contact discovery is one of nine checks in the full API — SEO audit, tech stack detection, security-header grading, product data, and AI-ready Markdown, all from the same one HTTP call. Free tier, 1,000 requests/month, no card required.",
        results_inner=_results_inner(demo_data),
        render_js=_RENDER_JS,
        extra_css=_EXTRA_CSS,
    )
    if demo_data:
        page.has_server_result = True
        page.res_url = str(demo_data.get("final_url") or demo_data.get("url") or "")
        page.res_status = f'{demo_data.get("status_code", "")} OK'
        page.res_time = f'⚡ {demo_data.get("execution_time_ms", "")} ms'
    return page


def render_contacts_tool(nonce: str, demo_data: dict | None = None) -> str:
    return render_tool_page(build_page(demo_data), nonce)
