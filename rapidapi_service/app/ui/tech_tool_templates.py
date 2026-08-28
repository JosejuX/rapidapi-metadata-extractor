"""
Free standalone "Tech Stack Checker" micro-tool — same growth rationale and
architecture as app/ui/security_tool_templates.py (a small single-purpose page
on top of an existing endpoint, indexable on its own for queries like
"what is this website built with" / "website technology checker").

Server-renders a default result for crawlability/SEO, then a client-side
script re-fetches live data on load and on every "Check" click. Backed by
GET /tools/api/tech-check (app/api/tools_tech.py) — a same-origin, no-RapidAPI-key
route gated only by the shared per-IP rate limiter, same pattern as
/demo/extract and /tools/api/security-check.
"""
from html import escape as _esc

TOOL_HTML = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Free Tech Stack Checker — See What Any Website Is Built With</title>
        <meta name="description" content="Find out what technologies a website runs on: CMS, JavaScript framework, analytics, CDN, e-commerce platform and more, each with a confidence score and the evidence it was detected from. No signup, no card.">
        <meta name="robots" content="index, follow">
        <link rel="canonical" href="https://webmetadataextractor.com/tech-stack-checker">
        <link rel="icon" type="image/png" href="https://webmetadataextractor.com/assets/logo.png">
        <link rel="apple-touch-icon" href="https://webmetadataextractor.com/assets/logo.png">
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;family=JetBrains+Mono:wght@400;500;700&amp;display=swap" rel="stylesheet">

        <meta property="og:type" content="website">
        <meta property="og:site_name" content="Web Metadata &amp; Contact Extractor API">
        <meta property="og:url" content="https://webmetadataextractor.com/tech-stack-checker">
        <meta property="og:title" content="Free Tech Stack Checker">
        <meta property="og:description" content="Find out what technologies a website runs on: CMS, JavaScript framework, analytics, CDN, e-commerce platform and more, each with a confidence score and the evidence it was detected from.">
        <meta property="og:image" content="https://webmetadataextractor.com/assets/logo.png">
        <meta property="og:image:width" content="500">
        <meta property="og:image:height" content="500">
        <meta property="og:image:type" content="image/png">
        <meta property="og:locale" content="en_US">

        <meta name="twitter:card" content="summary">
        <meta name="twitter:title" content="Free Tech Stack Checker">
        <meta name="twitter:description" content="Find out what technologies a website runs on, each with a confidence score and the evidence it was detected from.">
        <meta name="twitter:image" content="https://webmetadataextractor.com/assets/logo.png">

        <script type="application/ld+json" nonce="__CSP_NONCE__">
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Free Tech Stack Checker",
            "description": "Find out what technologies a website runs on: CMS, JavaScript framework, analytics, CDN, e-commerce platform and more, each with a confidence score and the evidence it was detected from.",
            "url": "https://webmetadataextractor.com/tech-stack-checker",
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "Any (Web)",
            "offers": {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "USD"
            },
            "author": {
                "@type": "Person",
                "name": "Juanjo Renau"
            },
            "sameAs": [
                "https://github.com/JosejuX/rapidapi-metadata-extractor",
                "https://webmetadataextractor.com/"
            ]
        }
        </script>
        <style nonce="__CSP_NONCE__">
            :root {
                --bg: #0a0d12;
                --surface: #12151b;
                --surface-2: #0d1015;
                --border: #2c323e;
                --text: #f0f2f5;
                --muted: #9aa2b0;
                --muted-2: #626a78;

                --accent: #e0893f;
                --accent-dim: #b56c31;
                --accent-soft: #241a10;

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
            body {
                margin: 0;
                background: var(--bg);
                color: var(--text);
                font-family: var(--sans);
                -webkit-font-smoothing: antialiased;
                line-height: 1.5;
            }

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

            .count-banner { display: flex; align-items: baseline; gap: 0.7rem; padding: 1.3rem 1.15rem; border-bottom: 1px solid var(--border); }
            .count-banner .big { font-family: var(--mono); font-weight: 700; font-size: 2rem; color: var(--accent); line-height: 1; }
            .count-banner .label { font-family: var(--font-display); font-weight: 700; font-size: 1.05rem; }
            .count-banner .caption { color: var(--muted); font-size: 0.85rem; }

            .tech-list { padding: 0.3rem 1.15rem 1.05rem; }
            .cat-group { padding: 0.95rem 0; border-bottom: 1px solid var(--border); }
            .cat-group:last-child { border-bottom: none; }
            .cat-name { font-family: var(--mono); font-size: 0.72rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted-2); margin-bottom: 0.6rem; }
            .tech-row { padding: 0.55rem 0; }
            .tech-row-top { display: flex; align-items: center; justify-content: space-between; gap: 0.7rem; }
            .tech-name { font-family: var(--font-display); font-weight: 700; font-size: 0.98rem; }
            .conf { font-family: var(--mono); font-size: 0.74rem; color: var(--muted-2); flex: none; }
            .conf-track { margin-top: 0.4rem; height: 5px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--border); overflow: hidden; }
            .conf-fill { height: 100%; border-radius: 999px; background: var(--accent); }
            .evidence { font-family: var(--mono); font-size: 0.75rem; color: var(--muted-2); margin-top: 0.45rem; background: var(--surface-2); border: 1px solid var(--border); border-radius: 7px; padding: 0.45rem 0.6rem; overflow-wrap: break-word; }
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

            @media (max-width: 480px) { .input-row { flex-direction: column; } button.analyze { padding: 0.75rem; } }
        </style>
    </head>
    <body>
        <div class="shell">
            <p class="eyebrow"><span class="pulse-dot"></span>Free tool — no signup required</p>
            <h1>See what any website is <span class="accent">built with</span>.</h1>
            <p class="sub">CMS, JavaScript framework, analytics, CDN, e-commerce platform and more — each with a confidence score and the exact evidence it was detected from.</p>

            <div class="panel input-card">
                <div class="input-row">
                    <div class="url-field">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
                        <input type="url" id="urlInput" value="__DEMO_URL__" placeholder="Enter a URL, e.g. https://example.com">
                    </div>
                    <button class="analyze" id="analyzeBtn" type="button">Check</button>
                </div>
                <div class="chips">
                    <span class="label">Try:</span>
                    <button class="chip" type="button" style="--chip-color:#e0893f" data-url="https://wordpress.org"><span class="dot" style="background:#e0893f"></span>wordpress.org</button>
                    <button class="chip" type="button" style="--chip-color:#4fb08a" data-url="https://shopify.com"><span class="dot" style="background:#4fb08a"></span>shopify.com</button>
                    <button class="chip" type="button" style="--chip-color:#b481d9" data-url="https://vercel.com"><span class="dot" style="background:#b481d9"></span>vercel.com</button>
                </div>
            </div>

            <div id="loading"><span class="spinner"></span><span>Fingerprinting the stack in real time…</span></div>
            <div id="error"></div>

            <div class="panel" id="results" style="__RESULTS_DISPLAY__">
                <div class="res-meta">
                    <span class="final-url" id="resUrl">__RES_URL__</span>
                    <span class="right">
                        <span class="status-ok" id="resStatus">__RES_STATUS__</span>
                        <span class="exec-time" id="resTime">__RES_TIME__</span>
                    </span>
                </div>
                <div class="count-banner" id="countBanner">__COUNT_BANNER__</div>
                <div class="tech-list" id="techList">__TECH_LIST__</div>
            </div>

            <div class="panel cta">
                <p>Tech detection is one of nine checks in the full API — SEO audit, security-header grading, public contacts, product data, and AI-ready Markdown, all from the same one HTTP call. Free tier, 1,000 requests/month, no card required.</p>
                <a class="btn" href="https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor" target="_blank" rel="noopener noreferrer">Try the full API free →</a>
            </div>

            <footer>
                Built on the <a href="https://webmetadataextractor.com/">Web Metadata &amp; Contact Extractor API</a>. Open source, MIT licensed.
                <div class="footer-links">
                    <a class="gh-link" href="https://github.com/JosejuX/rapidapi-metadata-extractor" target="_blank" rel="noopener noreferrer">
                        <svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"></path></svg>
                        GitHub
                    </a>
                    <a href="https://webmetadataextractor.com/security-headers-checker">Security Headers Checker</a>
                    <a href="https://webmetadataextractor.com/">Full API demo</a>
                </div>
            </footer>
        </div>

        <script nonce="__CSP_NONCE__">
            const CATEGORY_LABELS = {
                cms: "CMS", framework: "Framework", javascript: "JavaScript",
                analytics: "Analytics & Tag Managers", ecommerce: "E-commerce",
                cdn: "CDN & Hosting", server: "Server & Backend", hosting: "CDN & Hosting",
                advertising: "Advertising", marketing: "Marketing", payment: "Payments",
                security: "Security", tag_manager: "Analytics & Tag Managers",
                web_framework: "Framework", ui: "UI Library", font: "Fonts"
            };

            function clearChildren(el) { while (el.firstChild) el.removeChild(el.firstChild); }

            function catLabel(cat) {
                if (CATEGORY_LABELS[cat]) return CATEGORY_LABELS[cat];
                return String(cat || "Other").replace(/[_-]+/g, " ").replace(/\\b\\w/g, (c) => c.toUpperCase());
            }

            function countBanner(n) {
                const frag = document.createDocumentFragment();
                const big = document.createElement("span");
                big.className = "big";
                big.textContent = String(n);
                const label = document.createElement("span");
                label.className = "label";
                label.textContent = n === 1 ? "technology detected" : "technologies detected";
                const caption = document.createElement("span");
                caption.className = "caption";
                caption.textContent = n === 0
                    ? "Nothing matched the 40+ known signatures on this page."
                    : "Grouped by category, with detection confidence and evidence.";
                frag.appendChild(big); frag.appendChild(label); frag.appendChild(caption);
                return frag;
            }

            function techList(details) {
                const frag = document.createDocumentFragment();
                if (!details || !details.length) {
                    const note = document.createElement("div");
                    note.className = "empty-note";
                    note.textContent = "No known CMS, framework, analytics or CDN signatures were found in this page's HTML. Some stacks (custom backends, heavily proxied sites) simply do not expose fingerprints.";
                    frag.appendChild(note);
                    return frag;
                }
                const byCat = {};
                details.forEach((d) => {
                    const cat = d.category || "other";
                    (byCat[cat] = byCat[cat] || []).push(d);
                });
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
                            ev.className = "evidence";
                            ev.textContent = "Matched: " + d.evidence.join("  ·  ");
                            row.appendChild(ev);
                        }
                        group.appendChild(row);
                    });
                    frag.appendChild(group);
                });
                return frag;
            }

            async function checkUrl() {
                const url = document.getElementById("urlInput").value;
                if (!url) return;

                document.getElementById("analyzeBtn").disabled = true;
                document.getElementById("loading").style.display = "flex";
                document.getElementById("results").style.display = "none";
                document.getElementById("error").style.display = "none";

                try {
                    const res = await fetch(`/tools/api/tech-check?url=${encodeURIComponent(url)}`);
                    const data = await res.json();

                    document.getElementById("loading").style.display = "none";
                    document.getElementById("analyzeBtn").disabled = false;

                    if (!res.ok) {
                        const errBox = document.getElementById("error");
                        clearChildren(errBox);
                        const b = document.createElement("b"); b.textContent = `Request failed (${res.status}): `;
                        const span = document.createElement("span"); span.textContent = data.detail || "Unknown error.";
                        errBox.appendChild(b); errBox.appendChild(span);
                        errBox.style.display = "block";
                        return;
                    }

                    document.getElementById("results").style.display = "block";
                    document.getElementById("resUrl").textContent = data.final_url || data.url;
                    document.getElementById("resStatus").textContent = `${data.status_code} OK`;
                    document.getElementById("resTime").textContent = `⚡ ${data.execution_time_ms} ms`;

                    const details = data.technology_details || [];
                    const banner = document.getElementById("countBanner");
                    clearChildren(banner);
                    banner.appendChild(countBanner(details.length || (data.detected_technologies || []).length));

                    const list = document.getElementById("techList");
                    clearChildren(list);
                    list.appendChild(techList(details));

                } catch (err) {
                    document.getElementById("loading").style.display = "none";
                    document.getElementById("analyzeBtn").disabled = false;
                    const errBox = document.getElementById("error");
                    clearChildren(errBox);
                    const b = document.createElement("b"); b.textContent = "Connection error: ";
                    const span = document.createElement("span"); span.textContent = err.message;
                    errBox.appendChild(b); errBox.appendChild(span);
                    errBox.style.display = "block";
                }
            }

            document.getElementById("analyzeBtn").addEventListener("click", checkUrl);
            document.getElementById("urlInput").addEventListener("keydown", (e) => { if (e.key === "Enter") checkUrl(); });
            document.querySelectorAll(".chip").forEach((chip) => {
                chip.addEventListener("click", () => { document.getElementById("urlInput").value = chip.dataset.url; checkUrl(); });
            });

            window.onload = checkUrl;
        </script>
    </body>
    </html>
    """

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


def _cat_label(cat: str) -> str:
    if cat in _CATEGORY_LABELS:
        return _CATEGORY_LABELS[cat]
    return (cat or "Other").replace("_", " ").replace("-", " ").title()


def _count_banner_html(n: int) -> str:
    noun = "technology detected" if n == 1 else "technologies detected"
    caption = (
        "Nothing matched the 40+ known signatures on this page."
        if n == 0
        else "Grouped by category, with detection confidence and evidence."
    )
    return (
        f'<span class="big">{int(n)}</span>'
        f'<span class="label">{_esc(noun)}</span>'
        f'<span class="caption">{_esc(caption)}</span>'
    )


def _tech_list_html(details: list) -> str:
    if not details:
        return (
            '<div class="empty-note">No known CMS, framework, analytics or CDN '
            "signatures were found in this page's HTML. Some stacks (custom "
            "backends, heavily proxied sites) simply do not expose fingerprints.</div>"
        )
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
                ev_html = f'<div class="evidence">Matched: {_esc(joined)}</div>'
            rows.append(
                '<div class="tech-row">'
                '<div class="tech-row-top">'
                f'<span class="tech-name">{_esc(str(name))}</span>'
                f'<span class="conf">{pct}% confidence</span>'
                "</div>"
                f'<div class="conf-track"><div class="conf-fill" style="width:{width}%"></div></div>'
                f"{ev_html}"
                "</div>"
            )
        groups.append(
            '<div class="cat-group">'
            f'<div class="cat-name">{_esc(_cat_label(cat))}</div>'
            f'{"".join(rows)}'
            "</div>"
        )
    return "".join(groups)


def render_tech_tool(nonce: str, demo_data: dict | None = None) -> str:
    html = TOOL_HTML.replace("__CSP_NONCE__", nonce)
    html = html.replace("__DEMO_URL__", _esc("https://wordpress.org"))

    if demo_data:
        details = demo_data.get("technology_details") or []
        detected = demo_data.get("detected_technologies") or []
        count = len(details) or len(detected)
        html = html.replace("__RESULTS_DISPLAY__", "display:block;")
        html = html.replace("__RES_URL__", _esc(str(demo_data.get("final_url") or demo_data.get("url") or "")))
        html = html.replace("__RES_STATUS__", _esc(f'{demo_data.get("status_code", "")} OK'))
        html = html.replace("__RES_TIME__", _esc(f'⚡ {demo_data.get("execution_time_ms", "")} ms'))
        html = html.replace("__COUNT_BANNER__", _count_banner_html(count))
        html = html.replace("__TECH_LIST__", _tech_list_html(details))
    else:
        html = html.replace("__RESULTS_DISPLAY__", "display:none;")
        html = html.replace("__RES_URL__", "")
        html = html.replace("__RES_STATUS__", "")
        html = html.replace("__RES_TIME__", "")
        html = html.replace("__COUNT_BANNER__", "")
        html = html.replace("__TECH_LIST__", "")

    return html
