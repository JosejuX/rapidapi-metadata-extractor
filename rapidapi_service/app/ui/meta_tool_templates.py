"""Free standalone "Meta Tag / Open Graph Checker" micro-tool — built on
app.ui._tool_shell.

Targets organic queries like "check meta tags" / "open graph preview" /
"twitter card validator alternative". Backed by GET /tools/api/meta-check
(app/api/tools_meta.py) — a lightweight head-only fetch.
"""
from html import escape as _esc

from app.ui._tool_shell import ToolPage, render_tool_page

_EXTRA_CSS = """
    .preview { padding: 1.15rem; border-bottom: 1px solid var(--border); }
    .preview-card { border: 1px solid var(--border); border-radius: 12px; overflow: hidden; background: var(--surface-2); max-width: 480px; }
    .preview-card .img { width: 100%; aspect-ratio: 1.91 / 1; background: #05070a; display: flex; align-items: center; justify-content: center; padding: 0 1rem; color: var(--muted); font-family: var(--mono); font-size: 0.74rem; text-align: center; overflow-wrap: anywhere; }
    .preview-card .img.empty { color: var(--muted-2); }
    .preview-card .body { padding: 0.8rem 0.9rem; }
    .preview-card .dom { font-family: var(--mono); font-size: 0.72rem; color: var(--muted-2); text-transform: lowercase; }
    .preview-card .ttl { font-family: var(--font-display); font-weight: 700; font-size: 0.95rem; margin: 0.2rem 0; }
    .preview-card .dsc { color: var(--muted); font-size: 0.83rem; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    .tags { padding: 0.3rem 1.15rem 1.05rem; }
    .tag-row { display: flex; gap: 0.7rem; padding: 0.7rem 0; border-bottom: 1px solid var(--border); align-items: flex-start; }
    .tag-row:last-child { border-bottom: none; }
    .tag-key { font-family: var(--mono); font-size: 0.8rem; font-weight: 700; flex: none; width: 130px; }
    .tag-val { font-family: var(--mono); font-size: 0.8rem; color: var(--muted); overflow-wrap: anywhere; flex: 1; }
    .tag-val.missing { color: var(--bad); }
"""

_RENDER_JS = r"""
    const FIELDS = [
        ["title", "og:title / title"],
        ["description", "description"],
        ["og_image", "og:image"],
        ["site_name", "og:site_name"],
        ["language", "html lang"],
        ["favicon", "favicon"]
    ];

    function domainOf(u) { try { return new URL(u).hostname.replace(/^www\./, ""); } catch (e) { return u || ""; } }

    function renderResult(data) {
        const prev = document.getElementById("previewCard");
        const img = prev.querySelector(".img");
        if (data.og_image) {
            img.classList.remove("empty");
            img.textContent = "og:image → " + data.og_image;
        } else {
            img.classList.add("empty");
            img.textContent = "no og:image set";
        }
        prev.querySelector(".dom").textContent = domainOf(data.final_url || data.url);
        prev.querySelector(".ttl").textContent = data.title || "(no title)";
        prev.querySelector(".dsc").textContent = data.description || "(no description)";

        const tags = document.getElementById("tagList");
        clearChildren(tags);
        FIELDS.forEach(([key, label]) => {
            const row = document.createElement("div");
            row.className = "tag-row";
            const k = document.createElement("div");
            k.className = "tag-key";
            k.textContent = label;
            const v = document.createElement("div");
            v.className = "tag-val" + (data[key] ? "" : " missing");
            v.textContent = data[key] ? String(data[key]) : "— missing";
            row.appendChild(k); row.appendChild(v);
            tags.appendChild(row);
        });
    }
"""

_FIELDS = [
    ("title", "og:title / title"),
    ("description", "description"),
    ("og_image", "og:image"),
    ("site_name", "og:site_name"),
    ("language", "html lang"),
    ("favicon", "favicon"),
]


def _domain_of(u: str) -> str:
    from urllib.parse import urlparse

    try:
        host = urlparse(u).hostname or u
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return u or ""


def _results_inner(data: dict | None) -> str:
    if not data:
        return (
            '<div class="preview"><div class="preview-card" id="previewCard">'
            '<div class="img empty">no og:image set</div>'
            '<div class="body"><div class="dom"></div><div class="ttl"></div><div class="dsc"></div></div>'
            "</div></div>"
            '<div class="tags" id="tagList"></div>'
        )
    og_image = data.get("og_image")
    if og_image:
        img = f'<div class="img">og:image → {_esc(str(og_image))}</div>'
    else:
        img = '<div class="img empty">no og:image set</div>'
    dom = _domain_of(str(data.get("final_url") or data.get("url") or ""))
    title = data.get("title") or "(no title)"
    desc = data.get("description") or "(no description)"

    rows = []
    for key, label in _FIELDS:
        val = data.get(key)
        cls = "tag-val" if val else "tag-val missing"
        text = str(val) if val else "— missing"
        rows.append(
            f'<div class="tag-row"><div class="tag-key">{_esc(label)}</div>'
            f'<div class="{cls}">{_esc(text)}</div></div>'
        )
    return (
        f'<div class="preview"><div class="preview-card" id="previewCard">{img}'
        f'<div class="body"><div class="dom">{_esc(dom)}</div>'
        f'<div class="ttl">{_esc(str(title))}</div>'
        f'<div class="dsc">{_esc(str(desc))}</div></div></div></div>'
        f'<div class="tags" id="tagList">{"".join(rows)}</div>'
    )


def build_page(demo_data: dict | None) -> ToolPage:
    page = ToolPage(
        path="/meta-tag-checker",
        action_path="/tools/api/meta-check",
        title="Free Meta Tag & Open Graph Checker — Audit Any URL's Share Tags",
        description="Check any URL's meta tags and Open Graph data in one call: title, description, og:image, og:site_name, html lang and favicon, with a plain checklist of what's set and what's missing. No signup, no card.",
        jsonld_name="Free Meta Tag & Open Graph Checker",
        jsonld_category="DeveloperApplication",
        h1_html='Audit any URL’s <span class="accent">meta & Open Graph tags</span>.',
        sub="One call returns the title, description, og:image, og:site_name, html lang and favicon a page exposes for link previews — with a plain checklist of which are set and which are missing.",
        demo_url="https://github.com",
        presets=[
            ("github.com", "https://github.com", "#e0893f"),
            ("stripe.com", "https://stripe.com", "#4fb08a"),
            ("theverge.com", "https://www.theverge.com", "#b481d9"),
        ],
        loading_text="Fetching the page head…",
        cta_text="The link-preview / meta reader is one of nine checks in the full API — SEO audit, tech stack detection, security-header grading, public contacts, and AI-ready Markdown, all from the same one HTTP call. Free tier, 1,000 requests/month, no card required.",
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


def render_meta_tool(nonce: str, demo_data: dict | None = None) -> str:
    return render_tool_page(build_page(demo_data), nonce)
