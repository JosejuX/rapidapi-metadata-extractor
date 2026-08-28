"""Free standalone "Tech Stack Checker" micro-tool — built on app.ui._tool_shell.

Targets organic queries like "what is this website built with" / "website
technology checker". Backed by GET /tools/api/tech-check (app/api/tools_tech.py).
"""
from html import escape as _esc

from app.ui._tool_shell import ToolPage, render_tool_page

_CATEGORY_LABELS = {
    "cms": "CMS",
    "framework": "Framework",
    "javascript": "JavaScript",
    "analytics": "Analytics & Tag Managers",
    "ecommerce": "E-commerce",
    "cdn": "CDN & Hosting",
    "server": "Server & Backend",
    "hosting": "CDN & Hosting",
    "advertising": "Advertising",
    "marketing": "Marketing",
    "payment": "Payments",
    "security": "Security",
    "tag_manager": "Analytics & Tag Managers",
    "web_framework": "Framework",
    "ui": "UI Library",
    "font": "Fonts",
}

_EXTRA_CSS = """
    .cat-group { padding: 0.95rem 0; border-bottom: 1px solid var(--border); }
    .cat-group:last-child { border-bottom: none; }
    .cat-name { font-family: var(--mono); font-size: 0.72rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted-2); margin-bottom: 0.6rem; }
    .tech-row { padding: 0.55rem 0; }
    .tech-row-top { display: flex; align-items: center; justify-content: space-between; gap: 0.7rem; }
    .tech-name { font-family: var(--font-display); font-weight: 700; font-size: 0.98rem; }
    .conf { font-family: var(--mono); font-size: 0.74rem; color: var(--muted-2); flex: none; }
    .conf-track { margin-top: 0.4rem; height: 5px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--border); overflow: hidden; }
    .conf-fill { height: 100%; border-radius: 999px; background: var(--accent); }
"""

_RENDER_JS = r"""
    const CATEGORY_LABELS = {
        cms: "CMS", framework: "Framework", javascript: "JavaScript",
        analytics: "Analytics & Tag Managers", ecommerce: "E-commerce",
        cdn: "CDN & Hosting", server: "Server & Backend", hosting: "CDN & Hosting",
        advertising: "Advertising", marketing: "Marketing", payment: "Payments",
        security: "Security", tag_manager: "Analytics & Tag Managers",
        web_framework: "Framework", ui: "UI Library", font: "Fonts"
    };

    function catLabel(cat) {
        if (CATEGORY_LABELS[cat]) return CATEGORY_LABELS[cat];
        return String(cat || "Other").replace(/[_-]+/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
    }

    function renderResult(data) {
        const details = data.technology_details || [];
        const banner = document.getElementById("countBanner");
        clearChildren(banner);
        const n = details.length || (data.detected_technologies || []).length;
        const big = document.createElement("span"); big.className = "big"; big.textContent = String(n);
        const head = document.createElement("span"); head.className = "headline";
        head.textContent = n === 1 ? "technology detected" : "technologies detected";
        const cap = document.createElement("span"); cap.className = "caption";
        cap.textContent = n === 0 ? "Nothing matched the 40+ known signatures on this page."
                                  : "Grouped by category, with detection confidence and evidence.";
        banner.appendChild(big); banner.appendChild(head); banner.appendChild(cap);

        const list = document.getElementById("techList");
        clearChildren(list);
        if (!details.length) {
            const note = document.createElement("div");
            note.className = "empty-note";
            note.textContent = "No known CMS, framework, analytics or CDN signatures were found in this page's HTML. Some stacks (custom backends, heavily proxied sites) simply do not expose fingerprints.";
            list.appendChild(note);
            return;
        }
        const byCat = {};
        details.forEach((d) => { const c = d.category || "other"; (byCat[c] = byCat[c] || []).push(d); });
        Object.keys(byCat).forEach((cat) => {
            const group = document.createElement("div");
            group.className = "cat-group";
            const cn = document.createElement("div");
            cn.className = "cat-name";
            cn.textContent = catLabel(cat);
            group.appendChild(cn);
            byCat[cat].forEach((d) => {
                const row = document.createElement("div");
                row.className = "tech-row";
                const top = document.createElement("div");
                top.className = "tech-row-top";
                const name = document.createElement("span");
                name.className = "tech-name";
                name.textContent = d.name || "Unknown";
                const conf = document.createElement("span");
                conf.className = "conf";
                const pct = Math.round((Number(d.confidence) || 0) * 100);
                conf.textContent = pct + "% confidence";
                top.appendChild(name); top.appendChild(conf);
                row.appendChild(top);
                const track = document.createElement("div");
                track.className = "conf-track";
                const fill = document.createElement("div");
                fill.className = "conf-fill";
                fill.style.width = Math.max(4, Math.min(100, pct)) + "%";
                track.appendChild(fill);
                row.appendChild(track);
                if (d.evidence && d.evidence.length) {
                    const ev = document.createElement("div");
                    ev.className = "row-raw";
                    ev.textContent = "Matched: " + d.evidence.join("  ·  ");
                    row.appendChild(ev);
                }
                group.appendChild(row);
            });
            list.appendChild(group);
        });
    }
"""

def _cat_label(cat: str) -> str:
    if cat in _CATEGORY_LABELS:
        return _CATEGORY_LABELS[cat]
    return (cat or "Other").replace("_", " ").replace("-", " ").title()


def _results_inner(data: dict | None) -> str:
    if not data:
        return (
            '<div class="count-banner" id="countBanner"></div>'
            '<div class="rows" id="techList"></div>'
        )
    details = data.get("technology_details") or []
    detected = data.get("detected_technologies") or []
    count = len(details) or len(detected)
    noun = "technology detected" if count == 1 else "technologies detected"
    caption = (
        "Nothing matched the 40+ known signatures on this page."
        if count == 0
        else "Grouped by category, with detection confidence and evidence."
    )
    banner = (
        f'<span class="big">{count}</span>'
        f'<span class="headline">{_esc(noun)}</span>'
        f'<span class="caption">{_esc(caption)}</span>'
    )

    if not details:
        body = (
            '<div class="empty-note">No known CMS, framework, analytics or CDN '
            "signatures were found in this page's HTML. Some stacks (custom "
            "backends, heavily proxied sites) simply do not expose fingerprints.</div>"
        )
    else:
        by_cat: dict[str, list] = {}
        for d in details:
            cat = (d.get("category") or "other") if isinstance(d, dict) else "other"
            by_cat.setdefault(cat, []).append(d)
        groups = []
        for cat, items in by_cat.items():
            rows = []
            for d in items:
                name = d.get("name") or "Unknown"
                pct = round((float(d.get("confidence") or 0)) * 100)
                width = max(4, min(100, pct))
                evidence = d.get("evidence") or []
                ev_html = ""
                if evidence:
                    joined = "  ·  ".join(str(e) for e in evidence)
                    ev_html = f'<div class="row-raw">Matched: {_esc(joined)}</div>'
                rows.append(
                    '<div class="tech-row"><div class="tech-row-top">'
                    f'<span class="tech-name">{_esc(str(name))}</span>'
                    f'<span class="conf">{pct}% confidence</span></div>'
                    f'<div class="conf-track"><div class="conf-fill" style="width:{width}%"></div></div>'
                    f"{ev_html}</div>"
                )
            groups.append(
                '<div class="cat-group">'
                f'<div class="cat-name">{_esc(_cat_label(cat))}</div>'
                f'{"".join(rows)}</div>'
            )
        body = "".join(groups)

    return (
        f'<div class="count-banner" id="countBanner">{banner}</div>'
        f'<div class="rows" id="techList">{body}</div>'
    )


def build_page(demo_data: dict | None) -> ToolPage:
    page = ToolPage(
        path="/tech-stack-checker",
        action_path="/tools/api/tech-check",
        title="Free Tech Stack Checker — See What Any Website Is Built With",
        description="Find out what technologies a website runs on: CMS, JavaScript framework, analytics, CDN, e-commerce platform and more, each with a confidence score and the evidence it was detected from. No signup, no card.",
        jsonld_name="Free Tech Stack Checker",
        jsonld_category="DeveloperApplication",
        h1_html='See what any website is <span class="accent">built with</span>.',
        sub="CMS, JavaScript framework, analytics, CDN, e-commerce platform and more — each with a confidence score and the exact evidence it was detected from.",
        demo_url="https://wordpress.org",
        presets=[
            ("wordpress.org", "https://wordpress.org", "#e0893f"),
            ("shopify.com", "https://shopify.com", "#4fb08a"),
            ("vercel.com", "https://vercel.com", "#b481d9"),
        ],
        loading_text="Fingerprinting the stack in real time…",
        cta_text="Tech detection is one of nine checks in the full API — SEO audit, security-header grading, public contacts, product data, and AI-ready Markdown, all from the same one HTTP call. Free tier, 1,000 requests/month, no card required.",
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


def render_tech_tool(nonce: str, demo_data: dict | None = None) -> str:
    return render_tool_page(build_page(demo_data), nonce)
