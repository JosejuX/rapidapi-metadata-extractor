"""
Free standalone "Security Headers Checker" micro-tool (Growth backlog,
2026-08-22 discussion: a small single-purpose page on top of an existing
endpoint, launchable on its own on Product Hunt/Reddit rather than piggy-
backing on the main homepage's already-used launch moments).

Same architecture as app/ui/templates.py's home page: server-renders a
default result for crawlability/SEO, then a client-side script re-fetches
live data on load and on every "Check" click. Backed by GET
/tools/api/security-check (app/api/tools_security.py) — a same-origin,
no-RapidAPI-key route gated only by the shared per-IP rate limiter, same
pattern as /demo/extract.
"""
from html import escape as _esc

TOOL_HTML = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Free Security Headers Checker — HSTS, CSP, X-Frame-Options &amp; More</title>
        <meta name="description" content="Check any website's HTTP security headers for free: HSTS, Content-Security-Policy, X-Frame-Options, and more, each graded with a plain-English reason why it matters. No signup, no card.">
        <meta name="robots" content="index, follow">
        <link rel="canonical" href="https://webmetadataextractor.com/security-headers-checker">
        <link rel="icon" type="image/png" href="https://webmetadataextractor.com/assets/logo.png">
        <link rel="apple-touch-icon" href="https://webmetadataextractor.com/assets/logo.png">
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;family=JetBrains+Mono:wght@400;500;700&amp;display=swap" rel="stylesheet">

        <meta property="og:type" content="website">
        <meta property="og:site_name" content="Web Metadata &amp; Contact Extractor API">
        <meta property="og:url" content="https://webmetadataextractor.com/security-headers-checker">
        <meta property="og:title" content="Free Security Headers Checker">
        <meta property="og:description" content="Check any website's HTTP security headers for free: HSTS, CSP, X-Frame-Options, and more, each graded with a plain-English reason why it matters.">
        <meta property="og:image" content="https://webmetadataextractor.com/assets/logo.png">
        <meta property="og:image:width" content="500">
        <meta property="og:image:height" content="500">
        <meta property="og:image:type" content="image/png">
        <meta property="og:locale" content="en_US">

        <meta name="twitter:card" content="summary">
        <meta name="twitter:title" content="Free Security Headers Checker">
        <meta name="twitter:description" content="Check any website's HTTP security headers for free, each graded with a plain-English reason why it matters.">
        <meta name="twitter:image" content="https://webmetadataextractor.com/assets/logo.png">

        <script type="application/ld+json" nonce="__CSP_NONCE__">
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "Free Security Headers Checker",
            "description": "Check any website's HTTP security headers for free: HSTS, Content-Security-Policy, X-Frame-Options, and more, each graded with a plain-English reason why it matters.",
            "url": "https://webmetadataextractor.com/security-headers-checker",
            "applicationCategory": "SecurityApplication",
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

            .score-banner { display: flex; align-items: center; gap: 1rem; padding: 1.3rem 1.15rem; border-bottom: 1px solid var(--border); }
            .score-ring { position: relative; width: 76px; height: 76px; flex: none; }
            .score-ring svg { width: 100%; height: 100%; transform: rotate(-90deg); }
            .score-ring .track { fill: none; stroke: var(--border); stroke-width: 8; }
            .score-ring .fill { fill: none; stroke-width: 8; stroke-linecap: round; transition: stroke-dashoffset 0.7s cubic-bezier(.2,.8,.2,1); }
            .score-ring .num { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: var(--mono); font-weight: 700; font-size: 1.15rem; }
            .score-banner .label { font-family: var(--mono); font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted-2); margin-bottom: 0.3rem; }
            .score-banner .headline { font-family: var(--font-display); font-weight: 700; font-size: 1.1rem; }
            .score-banner .caption { color: var(--muted); font-size: 0.85rem; margin-top: 0.15rem; }

            .header-list { padding: 0.3rem 1.15rem 1.05rem; }
            .header-row { padding: 0.9rem 0; border-bottom: 1px solid var(--border); }
            .header-row:last-child { border-bottom: none; }
            .header-row-top { display: flex; align-items: center; justify-content: space-between; gap: 0.7rem; }
            .header-name { font-family: var(--mono); font-weight: 700; font-size: 0.9rem; }
            .header-explain { color: var(--muted); font-size: 0.83rem; margin-top: 0.35rem; line-height: 1.5; }
            .header-raw { font-family: var(--mono); font-size: 0.76rem; color: var(--muted-2); margin-top: 0.45rem; background: var(--surface-2); border: 1px solid var(--border); border-radius: 7px; padding: 0.45rem 0.6rem; overflow-wrap: break-word; }

            .badge { display: inline-flex; align-items: center; gap: 0.35rem; font-family: var(--mono); font-size: 0.76rem; padding: 0.24rem 0.6rem; border-radius: 7px; border: 1px solid var(--border); background: var(--surface-2); color: var(--text); flex: none; }
            .badge.good { color: var(--good); border-color: color-mix(in srgb, var(--good) 40%, var(--border)); }
            .badge.bad { color: var(--bad); border-color: color-mix(in srgb, var(--bad) 40%, var(--border)); }
            .badge.warn { color: var(--warn); border-color: color-mix(in srgb, var(--warn) 40%, var(--border)); }

            .cta { margin-top: 1.4rem; padding: 1.15rem; }
            .cta p { margin: 0 0 0.85rem; color: var(--muted); font-size: 0.9rem; }
            .cta a.btn { display: inline-flex; align-items: center; gap: 0.4rem; font-family: var(--sans); font-weight: 700; font-size: 0.87rem; color: var(--bg); background: var(--accent); border-radius: 9px; padding: 0.6rem 1rem; text-decoration: none; }
            .cta a.btn:hover { filter: brightness(1.1); }

            .embed-panel { margin-top: 1rem; padding: 1.15rem; }
            .embed-panel > p { margin: 0 0 0.85rem; color: var(--muted); font-size: 0.9rem; }
            .embed-code-row { display: flex; gap: 0.5rem; align-items: flex-start; }
            .embed-code-row textarea { flex: 1; font-family: var(--mono); font-size: 0.78rem; color: var(--text); background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 0.65rem 0.75rem; resize: none; height: 4.6rem; }
            .embed-copy-btn { font-family: var(--sans); font-size: 0.85rem; font-weight: 700; color: var(--text); background: var(--surface-2); border: 1px solid var(--border); border-radius: 9px; padding: 0.6rem 0.95rem; cursor: pointer; flex: none; transition: border-color 0.15s ease, color 0.15s ease; }
            .embed-copy-btn:hover { border-color: var(--accent); color: var(--accent); }
            .embed-preview { margin-top: 0.9rem; border: 1px solid var(--border); border-radius: 10px; overflow: hidden; }
            .embed-preview iframe { display: block; width: 100%; height: 340px; border: none; }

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
            <h1>Check any site's <span class="accent">security headers</span> for free.</h1>
            <p class="sub">HSTS, Content-Security-Policy, X-Frame-Options, and more — each graded on its actual value, not just presence, with a plain-English reason why it matters.</p>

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
                    <button class="chip" type="button" style="--chip-color:#e0893f" data-url="https://github.com"><span class="dot" style="background:#e0893f"></span>github.com</button>
                    <button class="chip" type="button" style="--chip-color:#4fb08a" data-url="https://stripe.com"><span class="dot" style="background:#4fb08a"></span>stripe.com</button>
                    <button class="chip" type="button" style="--chip-color:#b481d9" data-url="https://wikipedia.org"><span class="dot" style="background:#b481d9"></span>wikipedia.org</button>
                </div>
            </div>

            <div id="loading"><span class="spinner"></span><span>Fetching headers in real time…</span></div>
            <div id="error"></div>

            <div class="panel" id="results" style="__RESULTS_DISPLAY__">
                <div class="res-meta">
                    <span class="final-url" id="resUrl">__RES_URL__</span>
                    <span class="right">
                        <span class="status-ok" id="resStatus">__RES_STATUS__</span>
                        <span class="exec-time" id="resTime">__RES_TIME__</span>
                    </span>
                </div>
                <div class="score-banner" id="scoreBanner">__SCORE_BANNER__</div>
                <div class="header-list" id="headerList">__HEADER_LIST__</div>
            </div>

            <div class="panel cta">
                <p>This is one of nine checks in the full API — SEO audit, tech stack detection, public contacts, product data, and AI-ready Markdown, all from the same one HTTP call. Free tier, 1,000 requests/month, no card required.</p>
                <a class="btn" href="https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor" target="_blank" rel="noopener noreferrer">Try the full API free →</a>
            </div>

            <div class="panel embed-panel">
                <p>Run an agency or a dev blog? Embed this checker on your own site for free — visitors run real checks, no signup, no API key needed.</p>
                <div class="embed-code-row">
                    <textarea id="embedCode" readonly rows="3">&lt;iframe src="https://webmetadataextractor.com/embed/security-headers-checker" width="100%" height="380" style="border:1px solid #2c323e;border-radius:10px;" loading="lazy" title="Security Headers Checker"&gt;&lt;/iframe&gt;</textarea>
                    <button class="embed-copy-btn" id="embedCopyBtn" type="button">Copy code</button>
                </div>
                <div class="embed-preview">
                    <iframe src="/embed/security-headers-checker" loading="lazy" title="Security Headers Checker preview"></iframe>
                </div>
            </div>

            <footer>
                Built on the <a href="https://webmetadataextractor.com/">Web Metadata &amp; Contact Extractor API</a>. Open source, MIT licensed.
                <div class="footer-links">
                    <a class="gh-link" href="https://github.com/JosejuX/rapidapi-metadata-extractor" target="_blank" rel="noopener noreferrer">
                        <svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"></path></svg>
                        GitHub
                    </a>
                    <a href="https://webmetadataextractor.com/">Full API demo</a>
                </div>
            </footer>
        </div>

        <script nonce="__CSP_NONCE__">
            const HEADER_ORDER = ["strict_transport_security", "content_security_policy", "x_frame_options", "x_content_type_options", "referrer_policy", "permissions_policy"];
            const HEADER_LABELS = {
                strict_transport_security: "Strict-Transport-Security",
                content_security_policy: "Content-Security-Policy",
                x_frame_options: "X-Frame-Options",
                x_content_type_options: "X-Content-Type-Options",
                referrer_policy: "Referrer-Policy",
                permissions_policy: "Permissions-Policy"
            };
            const GRADE_TONE = { missing: "bad", weak: "bad", "report-only": "warn", reasonable: "warn", strong: "good" };
            const GRADE_LABEL = { missing: "Missing", weak: "Weak", "report-only": "Report-Only", reasonable: "Reasonable", strong: "Strong" };

            function clearChildren(el) { while (el.firstChild) el.removeChild(el.firstChild); }

            function scoreBanner(score) {
                const tone = score >= 80 ? 'good' : score >= 50 ? 'warn' : 'bad';
                const color = tone === 'good' ? 'var(--good)' : tone === 'warn' ? 'var(--warn)' : 'var(--bad)';
                const circ = 2 * Math.PI * 34;
                const offset = circ * (1 - score / 100);
                const wrap = document.createElement('div');
                wrap.className = 'score-ring';
                wrap.innerHTML = `<svg viewBox="0 0 80 80"><circle class="track" cx="40" cy="40" r="34"></circle><circle class="fill" cx="40" cy="40" r="34" stroke="${color}" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"></circle></svg><div class="num" style="color:${color}">${Math.round(score)}</div>`;
                const info = document.createElement('div');
                const headline = tone === 'good' ? 'Strong security headers' : tone === 'warn' ? 'Some headers missing or weak' : 'Weak security headers';
                const caption = tone === 'good' ? 'Most modern browser-side protections are in place.' : tone === 'warn' ? 'A few headers are missing, weak, or only report-only.' : 'Most of the standard protective headers are missing.';
                info.innerHTML = `<div class="label">Security score</div><div class="headline">${headline}</div><div class="caption">${caption}</div>`;
                const row = document.createElement('div');
                row.style.display = 'contents';
                row.appendChild(wrap); row.appendChild(info);
                const frag = document.createDocumentFragment();
                frag.appendChild(wrap); frag.appendChild(info);
                return frag;
            }

            function headerRows(headers, grades, explanations) {
                const frag = document.createDocumentFragment();
                HEADER_ORDER.forEach((key) => {
                    const grade = grades[key] || 'missing';
                    const tone = GRADE_TONE[grade] || 'bad';
                    const row = document.createElement('div');
                    row.className = 'header-row';

                    const top = document.createElement('div');
                    top.className = 'header-row-top';
                    const name = document.createElement('span');
                    name.className = 'header-name';
                    name.textContent = HEADER_LABELS[key] || key;
                    const badge = document.createElement('span');
                    badge.className = 'badge ' + tone;
                    badge.textContent = GRADE_LABEL[grade] || grade;
                    top.appendChild(name); top.appendChild(badge);
                    row.appendChild(top);

                    const explain = document.createElement('div');
                    explain.className = 'header-explain';
                    explain.textContent = explanations[key] || '';
                    row.appendChild(explain);

                    let rawValue = headers[key];
                    if (key === 'content_security_policy' && grade === 'report-only') {
                        rawValue = (headers.content_security_policy_report_only || '') + '  (report-only — not yet enforced)';
                    }
                    const raw = document.createElement('div');
                    raw.className = 'header-raw';
                    raw.textContent = rawValue ? rawValue : 'Not sent by this server.';
                    row.appendChild(raw);

                    frag.appendChild(row);
                });
                return frag;
            }

            async function checkUrl() {
                const url = document.getElementById('urlInput').value;
                if (!url) return;

                document.getElementById('analyzeBtn').disabled = true;
                document.getElementById('loading').style.display = 'flex';
                document.getElementById('results').style.display = 'none';
                document.getElementById('error').style.display = 'none';

                try {
                    const res = await fetch(`/tools/api/security-check?url=${encodeURIComponent(url)}`);
                    const data = await res.json();

                    document.getElementById('loading').style.display = 'none';
                    document.getElementById('analyzeBtn').disabled = false;

                    if (!res.ok) {
                        const errBox = document.getElementById('error');
                        clearChildren(errBox);
                        const b = document.createElement('b'); b.textContent = `Request failed (${res.status}): `;
                        const span = document.createElement('span'); span.textContent = data.detail || 'Unknown error.';
                        errBox.appendChild(b); errBox.appendChild(span);
                        errBox.style.display = 'block';
                        return;
                    }

                    document.getElementById('results').style.display = 'block';
                    document.getElementById('resUrl').textContent = data.final_url || data.url;
                    document.getElementById('resStatus').textContent = `${data.status_code} OK`;
                    document.getElementById('resTime').textContent = `⚡ ${data.execution_time_ms} ms`;

                    const banner = document.getElementById('scoreBanner');
                    clearChildren(banner);
                    banner.appendChild(scoreBanner(data.security_score_percentage || 0));

                    const list = document.getElementById('headerList');
                    clearChildren(list);
                    list.appendChild(headerRows(data.security_headers || {}, data.security_header_grades || {}, data.security_header_explanations || {}));

                } catch (err) {
                    document.getElementById('loading').style.display = 'none';
                    document.getElementById('analyzeBtn').disabled = false;
                    const errBox = document.getElementById('error');
                    clearChildren(errBox);
                    const b = document.createElement('b'); b.textContent = 'Connection error: ';
                    const span = document.createElement('span'); span.textContent = err.message;
                    errBox.appendChild(b); errBox.appendChild(span);
                    errBox.style.display = 'block';
                }
            }

            document.getElementById('analyzeBtn').addEventListener('click', checkUrl);
            document.getElementById('urlInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') checkUrl(); });
            document.querySelectorAll('.chip').forEach((chip) => {
                chip.addEventListener('click', () => { document.getElementById('urlInput').value = chip.dataset.url; checkUrl(); });
            });

            document.getElementById('embedCopyBtn').addEventListener('click', async () => {
                const btn = document.getElementById('embedCopyBtn');
                const ta = document.getElementById('embedCode');
                const code = ta.value;
                const timeout = (ms) => new Promise((_, reject) => setTimeout(() => reject(new Error('timeout')), ms));
                try {
                    await Promise.race([navigator.clipboard.writeText(code), timeout(800)]);
                } catch (e) {
                    try {
                        ta.select();
                        document.execCommand('copy');
                    } catch (e2) { /* nothing more we can do; code is visibly selected for manual copy */ }
                }
                const original = btn.textContent;
                btn.textContent = 'Copied!';
                setTimeout(() => { btn.textContent = original; }, 1500);
            });

            window.onload = checkUrl;
        </script>
    </body>
    </html>
    """

_HEADER_ORDER = [
    "strict_transport_security",
    "content_security_policy",
    "x_frame_options",
    "x_content_type_options",
    "referrer_policy",
    "permissions_policy",
]
_HEADER_LABELS = {
    "strict_transport_security": "Strict-Transport-Security",
    "content_security_policy": "Content-Security-Policy",
    "x_frame_options": "X-Frame-Options",
    "x_content_type_options": "X-Content-Type-Options",
    "referrer_policy": "Referrer-Policy",
    "permissions_policy": "Permissions-Policy",
}
_GRADE_TONE = {"missing": "bad", "weak": "bad", "report-only": "warn", "reasonable": "warn", "strong": "good"}
_GRADE_LABEL = {"missing": "Missing", "weak": "Weak", "report-only": "Report-Only", "reasonable": "Reasonable", "strong": "Strong"}


def _score_banner_html(score: float) -> str:
    tone = "good" if score >= 80 else "warn" if score >= 50 else "bad"
    color = {"good": "var(--good)", "warn": "var(--warn)", "bad": "var(--bad)"}[tone]
    circ = 2 * 3.14159265 * 34
    offset = circ * (1 - score / 100)
    headline = (
        "Strong security headers" if tone == "good"
        else "Some headers missing or weak" if tone == "warn"
        else "Weak security headers"
    )
    caption = (
        "Most modern browser-side protections are in place." if tone == "good"
        else "A few headers are missing, weak, or only report-only." if tone == "warn"
        else "Most of the standard protective headers are missing."
    )
    return (
        '<div class="score-ring"><svg viewBox="0 0 80 80">'
        '<circle class="track" cx="40" cy="40" r="34"></circle>'
        f'<circle class="fill" cx="40" cy="40" r="34" stroke="{color}" '
        f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{offset:.1f}"></circle>'
        "</svg>"
        f'<div class="num" style="color:{color}">{round(score)}</div></div>'
        f'<div><div class="label">Security score</div>'
        f'<div class="headline">{_esc(headline)}</div>'
        f'<div class="caption">{_esc(caption)}</div></div>'
    )


def _header_rows_html(headers: dict, grades: dict, explanations: dict) -> str:
    rows = []
    for key in _HEADER_ORDER:
        grade = grades.get(key, "missing")
        tone = _GRADE_TONE.get(grade, "bad")
        raw_value = headers.get(key)
        if key == "content_security_policy" and grade == "report-only":
            report_only = headers.get("content_security_policy_report_only") or ""
            raw_value = f"{report_only}  (report-only — not yet enforced)"
        rows.append(
            '<div class="header-row">'
            '<div class="header-row-top">'
            f'<span class="header-name">{_esc(_HEADER_LABELS[key])}</span>'
            f'<span class="badge {tone}">{_esc(_GRADE_LABEL.get(grade, grade))}</span>'
            "</div>"
            f'<div class="header-explain">{_esc(explanations.get(key, ""))}</div>'
            f'<div class="header-raw">{_esc(raw_value) if raw_value else "Not sent by this server."}</div>'
            "</div>"
        )
    return "".join(rows)


def render_security_tool(nonce: str, demo_data: dict | None = None) -> str:
    html = TOOL_HTML.replace("__CSP_NONCE__", nonce)
    html = html.replace("__DEMO_URL__", _esc("https://github.com"))

    if demo_data:
        score = demo_data.get("security_score_percentage") or 0
        headers = demo_data.get("security_headers") or {}
        grades = demo_data.get("security_header_grades") or {}
        explanations = demo_data.get("security_header_explanations") or {}
        html = html.replace("__RESULTS_DISPLAY__", "display:block;")
        html = html.replace("__RES_URL__", _esc(str(demo_data.get("final_url") or demo_data.get("url") or "")))
        html = html.replace("__RES_STATUS__", _esc(f'{demo_data.get("status_code", "")} OK'))
        html = html.replace("__RES_TIME__", _esc(f'⚡ {demo_data.get("execution_time_ms", "")} ms'))
        html = html.replace("__SCORE_BANNER__", _score_banner_html(score))
        html = html.replace("__HEADER_LIST__", _header_rows_html(headers, grades, explanations))
    else:
        html = html.replace("__RESULTS_DISPLAY__", "display:none;")
        html = html.replace("__RES_URL__", "")
        html = html.replace("__RES_STATUS__", "")
        html = html.replace("__RES_TIME__", "")
        html = html.replace("__SCORE_BANNER__", "")
        html = html.replace("__HEADER_LIST__", "")

    return html
