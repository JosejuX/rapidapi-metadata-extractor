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

_RAPIDAPI_URL = "https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor"

_CONTENT_HTML = f"""
<h2>What the tech stack checker detects</h2>
<p>Paste any URL above and this free tool fingerprints the technologies running behind
the page. It groups what it finds by category and scores each detection so you can tell
a certain match from a weak signal:</p>
<ul>
  <li><strong>CMS &amp; site builders</strong> &mdash; WordPress, Shopify, Wix, Squarespace, Webflow, Ghost, Drupal, Joomla, HubSpot CMS</li>
  <li><strong>JavaScript frameworks</strong> &mdash; React, Next.js, Vue, Nuxt, Angular, Svelte, Gatsby, Remix</li>
  <li><strong>Analytics &amp; tag managers</strong> &mdash; Google Analytics / GA4, Google Tag Manager, Segment, Plausible, Fathom, Hotjar</li>
  <li><strong>CDN &amp; hosting</strong> &mdash; Cloudflare, Vercel, Netlify, Fastly, AWS CloudFront, GitHub Pages</li>
  <li><strong>E-commerce &amp; payments</strong> &mdash; Shopify, WooCommerce, Magento, Stripe, PayPal, Snipcart</li>
  <li><strong>UI libraries &amp; fonts</strong> &mdash; Tailwind CSS, Bootstrap, Google Fonts, Font Awesome</li>
</ul>
<p>Every match comes with a confidence score from 0 to 100% and the exact evidence it was
detected from &mdash; a script URL, a header, a meta tag or a cookie &mdash; so you can verify it
yourself instead of trusting a black box.</p>

<h2>How website tech stack detection works</h2>
<p>The checker reads only what the page already sends to any visitor's browser. It never
logs in, never runs the site's JavaScript and never scans for vulnerabilities. Detection
comes from four passive signals:</p>
<ul>
  <li>HTML patterns and the <code>&lt;meta name="generator"&gt;</code> tag</li>
  <li>Script and stylesheet URLs &mdash; paths like <code>/wp-content/</code>, <code>cdn.shopify.com</code> or <code>/_next/static/</code></li>
  <li>HTTP response headers such as <code>Server</code>, <code>X-Powered-By</code> and <code>CF-Ray</code></li>
  <li>Cookie names, global JavaScript variables and inline configuration objects</li>
</ul>
<p>Because it is a passive check, a site with a custom in-house backend or a heavy reverse
proxy in front of it may expose few fingerprints or none at all. That is a limitation of
every website technology checker, this one included &mdash; a blank result usually means
"nothing detectable from the outside," not "nothing there."</p>

<h2>Tech Stack Checker vs Wappalyzer vs BuiltWith</h2>
<div class="cmp-wrap"><table class="cmp">
  <thead><tr><th>&nbsp;</th><th>This tool</th><th>Wappalyzer</th><th>BuiltWith</th></tr></thead>
  <tbody>
    <tr><th>Price for a URL lookup</th><td class="yes">Free, unlimited</td><td>Free (extension)</td><td>Limited free</td></tr>
    <tr><th>Signup or API key to start</th><td class="yes">None</td><td>Account for API</td><td>Account for API</td></tr>
    <tr><th>Free JSON API</th><td class="yes">Yes &mdash; 1,000 req/mo</td><td class="no">Paid only</td><td class="no">Paid only</td></tr>
    <tr><th>Confidence score + evidence shown</th><td class="yes">Yes</td><td>Partial</td><td class="no">No</td></tr>
    <tr><th>Open source detector</th><td class="yes">Yes (MIT)</td><td class="no">No</td><td class="no">No</td></tr>
    <tr><th>Historical / ownership data</th><td class="no">No</td><td class="no">No</td><td class="yes">Yes</td></tr>
  </tbody>
</table></div>
<p>BuiltWith is the better choice if you need historical adoption trends or firmographic
lookups across millions of domains. For a quick, honest "what is this site built with"
answer &mdash; with the evidence attached and a free API behind it &mdash; this tool is built for that.</p>

<h2>What you can use it for</h2>
<ul>
  <li><strong>Competitive research</strong> &mdash; see which CMS, framework and analytics stack a competitor runs</li>
  <li><strong>Sales &amp; lead qualification</strong> &mdash; filter prospects by the platform they are on before you reach out</li>
  <li><strong>Security review</strong> &mdash; spot an outdated CMS or an abandoned third-party script from the outside</li>
  <li><strong>Migration planning</strong> &mdash; inventory the scripts and services a site depends on before a redesign</li>
  <li><strong>Due diligence</strong> &mdash; check what an acquisition target actually built versus what the pitch deck claims</li>
</ul>
<p>Need this for many sites, or wired into a spreadsheet or a workflow? The
<a href="{_RAPIDAPI_URL}" target="_blank" rel="noopener noreferrer">full API</a> returns the same
tech-stack data as JSON from one HTTP call, alongside eight other checks &mdash; SEO audit,
security headers, metadata, public contacts and AI-ready Markdown &mdash; on a free tier of
1,000 requests a month.</p>
"""

_FAQ = [
    (
        "How do I check what tech stack a website uses?",
        "Paste the website's URL into the box above and press Check. The tool "
        "fingerprints the CMS, JavaScript framework, analytics, CDN and e-commerce "
        "platform from the page's HTML, script URLs, response headers and cookies, and "
        "shows each one with a confidence score and the evidence it matched on. No "
        "signup and no API key.",
    ),
    (
        "Is this tech stack checker free?",
        "Yes. This page is completely free with no account, no API key and no limit on "
        "how many URLs you can check. The API it is built on also has a free tier of "
        "1,000 requests a month if you want the same tech-stack data as JSON.",
    ),
    (
        "How do I find out what a website is built with?",
        "Enter the address and the checker groups everything it detects by category: "
        "CMS, framework, analytics, CDN, e-commerce, UI library and fonts. It works from "
        "signals the page already sends to any browser, so you get an answer in a "
        "second or two without installing anything.",
    ),
    (
        "How accurate is website technology detection?",
        "It is a passive check, so it is reliable for anything that leaves a fingerprint "
        "in the HTML, scripts, headers or cookies, which covers most mainstream CMSs, "
        "frameworks, analytics tools and CDNs. Custom in-house backends and heavily "
        "proxied sites expose little and may return few results. Every tech-stack "
        "checker shares this limit.",
    ),
    (
        "Does it detect JavaScript frameworks like React and Next.js?",
        "Yes. React, Next.js, Vue, Nuxt, Angular, Svelte, Gatsby and similar frameworks "
        "are detected from their build output and runtime markers, each with a "
        "confidence score.",
    ),
    (
        "Can I check the tech stack of many websites at once?",
        "Not on this page, which handles one URL at a time. The full API takes one URL "
        "per call plus a batch endpoint for up to 10 URLs, returning the same data as "
        "JSON. The free tier is 1,000 requests a month.",
    ),
    (
        "What is the difference between this and Wappalyzer?",
        "Wappalyzer is mainly a browser extension plus a paid API. This is a URL-based "
        "check with a free JSON API and an open-source (MIT) detector, and every result "
        "here shows the evidence each technology was matched on.",
    ),
]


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
        title="Free Tech Stack Checker — Check What Any Website Is Built With",
        description="Check what technology any website is built with — CMS, JavaScript framework, analytics, CDN and e-commerce platform — each with a confidence score and the evidence it was detected from. Free website tech stack analyzer, no signup, no card.",
        jsonld_name="Free Tech Stack Checker",
        jsonld_category="DeveloperApplication",
        h1_html='Check what any website is <span class="accent">built with</span>.',
        sub="A free website tech stack checker: CMS, JavaScript framework, analytics, CDN, e-commerce platform and more — each with a confidence score and the exact evidence it was detected from.",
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
        content_html=_CONTENT_HTML,
        faq=_FAQ,
    )
    if demo_data:
        page.has_server_result = True
        page.res_url = str(demo_data.get("final_url") or demo_data.get("url") or "")
        page.res_status = f'{demo_data.get("status_code", "")} OK'
        page.res_time = f'⚡ {demo_data.get("execution_time_ms", "")} ms'
    return page


def render_tech_tool(nonce: str, demo_data: dict | None = None) -> str:
    return render_tool_page(build_page(demo_data), nonce)
