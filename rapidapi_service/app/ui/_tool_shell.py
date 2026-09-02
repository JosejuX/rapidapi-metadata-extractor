"""
Shared page skeleton for the free standalone micro-tool pages
(/security-headers-checker was the first, hand-rolled; /tech-stack-checker and
the rest are built on this shell to avoid copy-pasting ~200 lines of identical
<head> + CSS + fetch glue per tool).

Each tool supplies: its SEO metadata, hero copy, preset chips, the inner markup
of the #results panel (server-rendered for crawlability), a JS `renderResult(data)`
body that repopulates that markup from a live JSON response, and the path of its
same-origin no-key action endpoint. The shell owns everything else: the shared
dark theme, the URL input card, the loading/error states, the result meta row
(URL / status / timing), the "part of the full API" CTA, and the footer.

All tool action endpoints follow the /demo/extract pattern: same-origin, no
RapidAPI key, gated only by the shared per-IP rate limiter, excluded from the
OpenAPI schema.
"""
from dataclasses import dataclass, field
from html import escape as _esc

SITE = "https://webmetadataextractor.com"

_SHARED_CSS = """
    :root {
        --bg: #0a0d12;
        --surface: #12151b;
        --surface-2: #0d1015;
        --border: #2c323e;
        --text: #f0f2f5;
        --muted: #9aa2b0;
        --muted-2: #626a78;
        --accent: #e0893f;
        --good: #4ade80;
        --warn: #fbbf24;
        --bad: #f87171;
        --bad-soft: #2a1414;
        --emerald-soft: #132218;
        --shadow: 0 1px 2px rgba(0, 0, 0, 0.4), 0 16px 40px -18px rgba(0, 0, 0, 0.7);
        --font-display: "Space Grotesk", "IBM Plex Sans", -apple-system, "Segoe UI", sans-serif;
        --mono: "JetBrains Mono", ui-monospace, "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
        --sans: "IBM Plex Sans", -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    * { box-sizing: border-box; }
    html, body { height: 100%; scrollbar-width: none; -ms-overflow-style: none; }
    html::-webkit-scrollbar, body::-webkit-scrollbar { display: none; }
    body { margin: 0; background: var(--bg); color: var(--text); font-family: var(--sans); -webkit-font-smoothing: antialiased; line-height: 1.5; }

    .shell { max-width: 760px; margin: 0 auto; padding: 2.5rem 1.25rem 4rem; }
    .eyebrow { display: inline-flex; align-items: center; gap: 0.45rem; font-family: var(--mono); font-size: 0.72rem; letter-spacing: 0.09em; text-transform: uppercase; color: var(--muted-2); margin: 0 0 0.75rem; }
    .pulse-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--good); box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.6); animation: pulse 2s ease-out infinite; }
    @keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.55); } 70% { box-shadow: 0 0 0 7px rgba(52, 211, 153, 0); } 100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); } }

    h1 { font-family: var(--font-display); font-weight: 700; font-size: clamp(1.7rem, 5vw, 2.35rem); letter-spacing: -0.015em; margin: 0 0 0.6rem; color: var(--text); }
    h1 .accent { color: var(--accent); }
    .sub { color: var(--muted); font-size: 1rem; max-width: 58ch; margin: 0; }

    .panel { background: var(--surface); border: 1px solid var(--border); border-radius: 16px; box-shadow: var(--shadow); }
    .input-card { margin-top: 1.6rem; padding: 1.15rem 1.15rem 1.3rem; }
    .input-row { display: flex; gap: 0.6rem; }
    .url-field { flex: 1; display: flex; align-items: center; gap: 0.55rem; background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 0 0.9rem; min-width: 0; }
    .url-field svg { flex: none; color: var(--muted-2); }
    input#urlInput { flex: 1; border: none; background: transparent; outline: none; color: var(--text); font-family: var(--mono); font-size: 0.94rem; padding: 0.72rem 0; min-width: 0; }
    input#urlInput::placeholder { color: var(--muted-2); }

    button.analyze { font-family: var(--sans); font-weight: 700; font-size: 0.92rem; color: var(--bg); background: var(--accent); border: none; border-radius: 10px; padding: 0 1.3rem; cursor: pointer; transition: filter 0.15s ease, transform 0.05s ease; }
    button.analyze:hover { filter: brightness(1.1); }
    button.analyze:active { transform: scale(0.97); }
    button.analyze:disabled { opacity: 0.6; cursor: progress; }
    button.analyze:focus-visible, .chip:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

    .chips { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.85rem; }
    .chips .label { font-size: 0.78rem; color: var(--muted-2); align-self: center; margin-right: 0.15rem; }
    .chip { display: inline-flex; align-items: center; gap: 0.4rem; font-family: var(--mono); font-size: 0.8rem; background: var(--surface-2); color: var(--muted); border: 1px solid var(--border); border-radius: 999px; padding: 0.34rem 0.8rem 0.34rem 0.65rem; cursor: pointer; transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease; }
    .chip .dot { width: 7px; height: 7px; border-radius: 50%; flex: none; }
    .chip:hover { color: var(--text); border-color: var(--chip-color, var(--accent)); }

    #loading { display: none; align-items: center; gap: 0.65rem; padding: 1.1rem 1.15rem; color: var(--muted); font-family: var(--mono); font-size: 0.88rem; margin-top: 1.15rem; }
    .spinner { width: 15px; height: 15px; border-radius: 50%; border: 2px solid var(--border); border-top-color: var(--accent); animation: spin 0.7s linear infinite; flex: none; }
    @keyframes spin { to { transform: rotate(360deg); } }

    #error { display: none; margin-top: 1.15rem; padding: 1rem 1.15rem; border-radius: 14px; background: var(--bad-soft); border: 1px solid color-mix(in srgb, var(--bad) 40%, var(--border)); color: var(--text); font-size: 0.9rem; }
    #error b { color: var(--bad); }

    #results { margin-top: 1.15rem; display: none; }
    .res-meta { display: flex; justify-content: space-between; align-items: center; padding: 0.9rem 1.15rem; border-bottom: 1px solid var(--border); gap: 0.75rem; flex-wrap: wrap; }
    .res-meta .final-url { font-family: var(--mono); font-size: 0.85rem; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .res-meta .right { display: flex; gap: 0.6rem; align-items: center; font-family: var(--mono); font-size: 0.8rem; }
    .status-ok { background: var(--emerald-soft); color: var(--good); border-radius: 6px; padding: 0.2rem 0.55rem; font-weight: 700; }
    .exec-time { color: var(--muted-2); }

    .score-banner { display: flex; align-items: center; gap: 1rem; padding: 1.3rem 1.15rem; border-bottom: 1px solid var(--border); }
    .score-ring { position: relative; width: 76px; height: 76px; flex: none; }
    .score-ring svg { width: 100%; height: 100%; transform: rotate(-90deg); }
    .score-ring .track { fill: none; stroke: var(--border); stroke-width: 8; }
    .score-ring .fill { fill: none; stroke-width: 8; stroke-linecap: round; transition: stroke-dashoffset 0.7s cubic-bezier(.2,.8,.2,1); }
    .score-ring .num { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: var(--mono); font-weight: 700; font-size: 1.15rem; }
    .score-banner .label { font-family: var(--mono); font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted-2); margin-bottom: 0.3rem; }
    .score-banner .headline { font-family: var(--font-display); font-weight: 700; font-size: 1.1rem; }
    .score-banner .caption { color: var(--muted); font-size: 0.85rem; margin-top: 0.15rem; }

    .count-banner { display: flex; align-items: baseline; gap: 0.7rem; padding: 1.3rem 1.15rem; border-bottom: 1px solid var(--border); flex-wrap: wrap; }
    .count-banner .big { font-family: var(--mono); font-weight: 700; font-size: 2rem; color: var(--accent); line-height: 1; }
    .count-banner .headline { font-family: var(--font-display); font-weight: 700; font-size: 1.05rem; }
    .count-banner .caption { color: var(--muted); font-size: 0.85rem; }

    .rows { padding: 0.3rem 1.15rem 1.05rem; }
    .row { padding: 0.85rem 0; border-bottom: 1px solid var(--border); }
    .row:last-child { border-bottom: none; }
    .row-top { display: flex; align-items: center; justify-content: space-between; gap: 0.7rem; }
    .row-name { font-family: var(--mono); font-weight: 700; font-size: 0.88rem; }
    .row-explain { color: var(--muted); font-size: 0.83rem; margin-top: 0.35rem; line-height: 1.5; }
    .row-raw { font-family: var(--mono); font-size: 0.76rem; color: var(--muted-2); margin-top: 0.45rem; background: var(--surface-2); border: 1px solid var(--border); border-radius: 7px; padding: 0.45rem 0.6rem; overflow-wrap: break-word; white-space: pre-wrap; }

    .badge { display: inline-flex; align-items: center; gap: 0.35rem; font-family: var(--mono); font-size: 0.76rem; padding: 0.24rem 0.6rem; border-radius: 7px; border: 1px solid var(--border); background: var(--surface-2); color: var(--text); flex: none; }
    .badge.good { color: var(--good); border-color: color-mix(in srgb, var(--good) 40%, var(--border)); }
    .badge.bad { color: var(--bad); border-color: color-mix(in srgb, var(--bad) 40%, var(--border)); }
    .badge.warn { color: var(--warn); border-color: color-mix(in srgb, var(--warn) 40%, var(--border)); }

    .empty-note { padding: 1.4rem 1.15rem; color: var(--muted); font-size: 0.9rem; }

    .cta { margin-top: 1.4rem; padding: 1.15rem; }
    .cta p { margin: 0 0 0.85rem; color: var(--muted); font-size: 0.9rem; }
    .cta a.btn { display: inline-flex; align-items: center; gap: 0.4rem; font-family: var(--sans); font-weight: 700; font-size: 0.87rem; color: var(--bg); background: var(--accent); border-radius: 9px; padding: 0.6rem 1rem; text-decoration: none; }
    .cta a.btn:hover { filter: brightness(1.1); }

    footer { margin-top: 1.85rem; font-size: 0.8rem; color: var(--muted-2); text-align: center; line-height: 1.6; }
    footer a { color: var(--accent); }
    .footer-links { display: flex; align-items: center; justify-content: center; gap: 1.1rem; margin-top: 0.85rem; flex-wrap: wrap; }
    .gh-link { display: inline-flex; align-items: center; gap: 0.4rem; color: var(--text) !important; }
    .gh-link:hover { color: var(--accent) !important; }

    .prose { margin-top: 2.4rem; }
    .prose h2 { font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; letter-spacing: -0.01em; margin: 2rem 0 0.7rem; color: var(--text); }
    .prose h2:first-child { margin-top: 0; }
    .prose h3 { font-family: var(--font-display); font-weight: 700; font-size: 0.98rem; margin: 1.3rem 0 0.5rem; color: var(--text); }
    .prose p { color: var(--muted); font-size: 0.92rem; line-height: 1.65; margin: 0 0 0.85rem; }
    .prose ul { color: var(--muted); font-size: 0.92rem; line-height: 1.6; margin: 0 0 0.95rem; padding-left: 1.15rem; }
    .prose li { margin: 0.3rem 0; }
    .prose li::marker { color: var(--muted-2); }
    .prose a { color: var(--accent); }
    .prose strong { color: var(--text); font-weight: 600; }
    .cmp-wrap { overflow-x: auto; margin: 0.4rem 0 1.1rem; border: 1px solid var(--border); border-radius: 12px; }
    table.cmp { border-collapse: collapse; width: 100%; font-size: 0.86rem; min-width: 460px; }
    table.cmp th, table.cmp td { text-align: left; padding: 0.65rem 0.85rem; border-bottom: 1px solid var(--border); }
    table.cmp thead th { font-family: var(--mono); font-size: 0.72rem; letter-spacing: 0.05em; text-transform: uppercase; color: var(--muted-2); background: var(--surface-2); }
    table.cmp tbody th { font-weight: 600; color: var(--text); font-family: var(--sans); }
    table.cmp td { color: var(--muted); }
    table.cmp tr:last-child th, table.cmp tr:last-child td { border-bottom: none; }
    table.cmp .yes { color: var(--good); }
    table.cmp .no { color: var(--muted-2); }

    .faq { margin-top: 2.4rem; }
    .faq h2 { font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; margin: 0 0 0.9rem; color: var(--text); }
    .faq details { border: 1px solid var(--border); border-radius: 12px; background: var(--surface); margin-bottom: 0.6rem; padding: 0 1.05rem; }
    .faq summary { font-family: var(--font-display); font-weight: 700; font-size: 0.94rem; color: var(--text); cursor: pointer; padding: 0.9rem 0; list-style: none; display: flex; justify-content: space-between; gap: 0.8rem; }
    .faq summary::-webkit-details-marker { display: none; }
    .faq summary::after { content: "+"; font-family: var(--mono); color: var(--muted-2); flex: none; }
    .faq details[open] summary::after { content: "\\2212"; }
    .faq details[open] summary { border-bottom: 1px solid var(--border); }
    .faq .faq-a { color: var(--muted); font-size: 0.9rem; line-height: 1.65; padding: 0.85rem 0 1rem; }
    .faq .faq-a p { margin: 0 0 0.7rem; }
    .faq .faq-a p:last-child { margin-bottom: 0; }
    .faq .faq-a a { color: var(--accent); }

    @media (max-width: 480px) { .input-row { flex-direction: column; } button.analyze { padding: 0.75rem; } }
"""

_GH_ICON = (
    '<svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor">'
    '<path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 '
    "0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 "
    "1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 "
    "0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 "
    "1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 "
    "3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 "
    '.21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"></path></svg>'
)

_ALL_TOOLS = [
    ("/security-headers-checker", "Security Headers Checker"),
    ("/tech-stack-checker", "Tech Stack Checker"),
    ("/website-seo-audit", "SEO Audit"),
    ("/find-email-address", "Email Finder"),
    ("/url-to-markdown", "URL to Markdown"),
    ("/meta-tag-checker", "Meta Tag Checker"),
]


@dataclass
class ToolPage:
    """Everything a single micro-tool page needs the shell to render.

    `results_inner` is the inner HTML of the #results panel below the meta row.
    It MUST always contain the stable element IDs that `render_js`'s
    `renderResult(data)` targets — when demo_data is available those IDs are
    pre-filled with crawlable content, otherwise they render empty and the
    client's window.onload fetch fills them. This keeps the server-rendered
    DOM and the client-updated DOM structurally identical.
    """
    path: str                       # e.g. "/website-seo-audit"
    action_path: str                # e.g. "/tools/api/seo-check"
    title: str                      # <title> and og:title
    description: str                # meta description / og:description
    jsonld_name: str
    jsonld_category: str            # schema.org applicationCategory
    h1_html: str                    # may contain <span class="accent">...</span>
    sub: str
    demo_url: str                   # value pre-filled in the URL box
    presets: list                   # list[tuple[label, url, hex_color]]
    loading_text: str
    cta_text: str
    results_inner: str              # inner HTML of #results (stable IDs, maybe pre-filled)
    render_js: str                  # body of: function renderResult(data) { ... }  (+ any helpers)
    extra_css: str = ""
    # Optional long-form SEO content rendered below the CTA (trusted, hand-authored
    # HTML — never scraped/user content). `content_html` is dropped verbatim inside
    # <section class="prose">; `faq` is a list of (question, answer_html) pairs
    # rendered as a visible <details> accordion AND emitted as FAQPage JSON-LD.
    content_html: str = ""
    faq: list = field(default_factory=list)
    has_server_result: bool = False
    res_url: str = ""
    res_status: str = ""
    res_time: str = ""


def _footer_links(current_path: str) -> str:
    links = [
        f'<a href="{SITE}{p}">{_esc(label)}</a>'
        for p, label in _ALL_TOOLS
        if p != current_path
    ]
    links.append(f'<a href="{SITE}/">Full API demo</a>')
    return (
        f'<a class="gh-link" href="https://github.com/JosejuX/rapidapi-metadata-extractor" '
        f'target="_blank" rel="noopener noreferrer">{_GH_ICON} GitHub</a>' + "".join(links)
    )


def _chips_html(presets: list) -> str:
    out = ['<span class="label">Try:</span>']
    for label, url, color in presets:
        out.append(
            f'<button class="chip" type="button" style="--chip-color:{_esc(color)}" '
            f'data-url="{_esc(url)}"><span class="dot" style="background:{_esc(color)}"></span>'
            f"{_esc(label)}</button>"
        )
    return "".join(out)


def _faq_blocks(faq: list, nonce: str) -> tuple[str, str]:
    """Return (visible <details> accordion HTML, FAQPage JSON-LD <script>).

    Each `faq` entry is (question, answer) with plain-text answer; blank lines in
    the answer split into paragraphs for display and are joined with a space for
    the JSON-LD `text` value.
    """
    if not faq:
        return "", ""
    items = []
    ld_items = []
    for question, answer in faq:
        paras = [p.strip() for p in str(answer).split("\n\n") if p.strip()]
        answer_html = "".join(f"<p>{_esc(p)}</p>" for p in paras)
        items.append(
            "<details><summary>"
            f"{_esc(str(question))}</summary>"
            f'<div class="faq-a">{answer_html}</div></details>'
        )
        ld_items.append(
            "{"
            f'"@type": "Question", "name": {_json_str(str(question))}, '
            '"acceptedAnswer": {"@type": "Answer", "text": '
            f"{_json_str(' '.join(paras))}"
            "}}"
        )
    section = (
        '<section class="faq"><h2>Frequently asked questions</h2>'
        f'{"".join(items)}</section>'
    )
    jsonld = (
        f'<script type="application/ld+json" nonce="{nonce}">'
        '{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": ['
        f'{", ".join(ld_items)}]}}</script>'
    )
    return section, jsonld


def render_tool_page(page: ToolPage, nonce: str) -> str:
    canonical = f"{SITE}{page.path}"
    results_display = "display:block;" if page.has_server_result else "display:none;"
    results_inner = page.results_inner
    prose_block = (
        f'<section class="prose">{page.content_html}</section>'
        if page.content_html
        else ""
    )
    faq_block, faq_jsonld = _faq_blocks(page.faq, nonce)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{_esc(page.title)}</title>
    <meta name="description" content="{_esc(page.description)}">
    <meta name="robots" content="index, follow">
    <link rel="canonical" href="{canonical}">
    <link rel="icon" type="image/png" href="{SITE}/assets/logo.png">
    <link rel="apple-touch-icon" href="{SITE}/assets/logo.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;family=JetBrains+Mono:wght@400;500;700&amp;display=swap" rel="stylesheet">

    <meta property="og:type" content="website">
    <meta property="og:site_name" content="Web Metadata &amp; Contact Extractor API">
    <meta property="og:url" content="{canonical}">
    <meta property="og:title" content="{_esc(page.title)}">
    <meta property="og:description" content="{_esc(page.description)}">
    <meta property="og:image" content="{SITE}/assets/logo.png">
    <meta property="og:image:width" content="500">
    <meta property="og:image:height" content="500">
    <meta property="og:image:type" content="image/png">
    <meta property="og:locale" content="en_US">
    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="{_esc(page.title)}">
    <meta name="twitter:description" content="{_esc(page.description)}">
    <meta name="twitter:image" content="{SITE}/assets/logo.png">

    <script type="application/ld+json" nonce="{nonce}">
    {{
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": {_json_str(page.jsonld_name)},
        "description": {_json_str(page.description)},
        "url": "{canonical}",
        "applicationCategory": {_json_str(page.jsonld_category)},
        "operatingSystem": "Any (Web)",
        "offers": {{ "@type": "Offer", "price": "0", "priceCurrency": "USD" }},
        "author": {{ "@type": "Person", "name": "Juanjo Renau" }},
        "sameAs": ["https://github.com/JosejuX/rapidapi-metadata-extractor", "{SITE}/"]
    }}
    </script>
    {faq_jsonld}
    <style nonce="{nonce}">{_SHARED_CSS}{page.extra_css}</style>
</head>
<body>
    <div class="shell">
        <p class="eyebrow"><span class="pulse-dot"></span>Free tool — no signup required</p>
        <h1>{page.h1_html}</h1>
        <p class="sub">{_esc(page.sub)}</p>

        <div class="panel input-card">
            <div class="input-row">
                <div class="url-field">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
                    <input type="url" id="urlInput" value="{_esc(page.demo_url)}" placeholder="Enter a URL, e.g. https://example.com">
                </div>
                <button class="analyze" id="analyzeBtn" type="button">Check</button>
            </div>
            <div class="chips">{_chips_html(page.presets)}</div>
        </div>

        <div id="loading"><span class="spinner"></span><span>{_esc(page.loading_text)}</span></div>
        <div id="error"></div>

        <div class="panel" id="results" style="{results_display}">
            <div class="res-meta">
                <span class="final-url" id="resUrl">{_esc(page.res_url)}</span>
                <span class="right">
                    <span class="status-ok" id="resStatus">{_esc(page.res_status)}</span>
                    <span class="exec-time" id="resTime">{_esc(page.res_time)}</span>
                </span>
            </div>
            {results_inner}
        </div>

        <div class="panel cta">
            <p>{_esc(page.cta_text)}</p>
            <a class="btn" href="https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor" target="_blank" rel="noopener noreferrer">Try the full API free →</a>
        </div>

        {prose_block}
        {faq_block}

        <footer>
            Built on the <a href="{SITE}/">Web Metadata &amp; Contact Extractor API</a>. Open source, MIT licensed.
            <div class="footer-links">{_footer_links(page.path)}</div>
        </footer>
    </div>

    <script nonce="{nonce}">
        function clearChildren(el) {{ while (el.firstChild) el.removeChild(el.firstChild); }}
        function isSafeHttpUrl(u) {{
            try {{ const p = new URL(u, window.location.origin).protocol; return p === "http:" || p === "https:"; }}
            catch (e) {{ return false; }}
        }}
        function isEmailLike(s) {{ return /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(s); }}
        function showError(prefix, msg) {{
            const box = document.getElementById("error");
            clearChildren(box);
            const b = document.createElement("b"); b.textContent = prefix;
            const s = document.createElement("span"); s.textContent = msg;
            box.appendChild(b); box.appendChild(s);
            box.style.display = "block";
        }}

        {page.render_js}

        async function checkUrl() {{
            const url = document.getElementById("urlInput").value;
            if (!url) return;
            document.getElementById("analyzeBtn").disabled = true;
            document.getElementById("loading").style.display = "flex";
            document.getElementById("results").style.display = "none";
            document.getElementById("error").style.display = "none";
            try {{
                const res = await fetch("{page.action_path}?url=" + encodeURIComponent(url));
                const data = await res.json();
                document.getElementById("loading").style.display = "none";
                document.getElementById("analyzeBtn").disabled = false;
                if (!res.ok) {{
                    showError("Request failed (" + res.status + "): ", data.detail || "Unknown error.");
                    return;
                }}
                document.getElementById("results").style.display = "block";
                document.getElementById("resUrl").textContent = data.final_url || data.url || "";
                document.getElementById("resStatus").textContent = (data.status_code || "") + " OK";
                document.getElementById("resTime").textContent = "⚡ " + (data.execution_time_ms) + " ms";
                renderResult(data);
            }} catch (err) {{
                document.getElementById("loading").style.display = "none";
                document.getElementById("analyzeBtn").disabled = false;
                showError("Connection error: ", err.message);
            }}
        }}

        document.getElementById("analyzeBtn").addEventListener("click", checkUrl);
        document.getElementById("urlInput").addEventListener("keydown", (e) => {{ if (e.key === "Enter") checkUrl(); }});
        document.querySelectorAll(".chip").forEach((chip) => {{
            chip.addEventListener("click", () => {{ document.getElementById("urlInput").value = chip.dataset.url; checkUrl(); }});
        }});
        window.onload = checkUrl;
    </script>
</body>
</html>
"""


def _json_str(s: str) -> str:
    """JSON-encode a string for embedding inside a <script type="application/ld+json">
    block. `</` is broken up so a value can never terminate the script element early."""
    import json
    return json.dumps(s).replace("</", "<\\/")


def is_safe_http_url(u: str) -> bool:
    """True only for http/https URLs — used to gate scraped hrefs, matching the
    homepage's isSafeHttpUrl client-side check."""
    return isinstance(u, str) and (u.startswith("http://") or u.startswith("https://"))


# --- small server-side render helpers reused by several tools --------------

def score_ring_inner(score: float, headline: str, caption: str, label: str = "Score") -> str:
    """Inner HTML for a `.score-banner` container (the ring + the label block)."""
    tone = "good" if score >= 80 else "warn" if score >= 50 else "bad"
    color = {"good": "var(--good)", "warn": "var(--warn)", "bad": "var(--bad)"}[tone]
    circ = 2 * 3.14159265 * 34
    offset = circ * (1 - score / 100)
    return (
        '<div class="score-ring"><svg viewBox="0 0 80 80">'
        '<circle class="track" cx="40" cy="40" r="34"></circle>'
        f'<circle class="fill" cx="40" cy="40" r="34" stroke="{color}" '
        f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{offset:.1f}"></circle></svg>'
        f'<div class="num" style="color:{color}">{round(score)}</div></div>'
        f'<div><div class="label">{_esc(label)}</div><div class="headline">{_esc(headline)}</div>'
        f'<div class="caption">{_esc(caption)}</div></div>'
    )
