"""
Embeddable "Security Headers Checker" widget (Growth backlog, 2026-08-22 /
2026-08-25 discussion: a passive-distribution widget agencies and devs can
drop into their own sites, each embed carrying a "Powered by" link back).

Deliberately minimal chrome -- no hero copy, no branding beyond a small
footer credit -- since this renders inside someone else's page via
<iframe>. Backed by the same GET /tools/api/security-check action route as
the full standalone tool (app/api/tools_security.py); this page just omits
the marketing shell around it. See app/security/response_headers.py for why
/embed/* is the one path prefix allowed to be framed at all.
"""
from html import escape as _esc

EMBED_HTML = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Security Headers Checker</title>
        <meta name="robots" content="noindex, nofollow">
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&amp;family=JetBrains+Mono:wght@400;500;700&amp;display=swap" rel="stylesheet">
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
                --good: #4ade80;
                --warn: #fbbf24;
                --bad: #f87171;
                --bad-soft: #2a1414;
                --emerald-soft: #132218;
                --mono: "JetBrains Mono", ui-monospace, "SFMono-Regular", Consolas, monospace;
                --sans: "IBM Plex Sans", -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
            }
            * { box-sizing: border-box; }
            html, body { margin: 0; scrollbar-width: none; -ms-overflow-style: none; }
            html::-webkit-scrollbar, body::-webkit-scrollbar { display: none; }
            body { background: var(--bg); color: var(--text); font-family: var(--sans); line-height: 1.5; padding: 0.9rem; -webkit-font-smoothing: antialiased; }

            .input-row { display: flex; gap: 0.5rem; }
            .url-field { flex: 1; display: flex; align-items: center; gap: 0.5rem; background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 0 0.7rem; min-width: 0; }
            .url-field svg { flex: none; color: var(--muted-2); }
            input#urlInput { flex: 1; border: none; background: transparent; outline: none; color: var(--text); font-family: var(--mono); font-size: 0.86rem; padding: 0.58rem 0; min-width: 0; }
            input#urlInput::placeholder { color: var(--muted-2); }
            button.analyze { font-family: var(--sans); font-weight: 700; font-size: 0.84rem; color: var(--bg); background: var(--accent); border: none; border-radius: 8px; padding: 0 1rem; cursor: pointer; }
            button.analyze:hover { filter: brightness(1.1); }
            button.analyze:disabled { opacity: 0.6; cursor: progress; }

            #loading { display: none; align-items: center; gap: 0.5rem; padding: 0.7rem 0.1rem; color: var(--muted); font-family: var(--mono); font-size: 0.78rem; }
            .spinner { width: 12px; height: 12px; border-radius: 50%; border: 2px solid var(--border); border-top-color: var(--accent); animation: spin 0.7s linear infinite; flex: none; }
            @keyframes spin { to { transform: rotate(360deg); } }

            #error { display: none; margin-top: 0.8rem; padding: 0.7rem 0.85rem; border-radius: 10px; background: var(--bad-soft); border: 1px solid color-mix(in srgb, var(--bad) 40%, var(--border)); color: var(--text); font-size: 0.82rem; }
            #error b { color: var(--bad); }

            #results { margin-top: 0.9rem; display: none; }
            .score-banner { display: flex; align-items: center; gap: 0.8rem; padding-bottom: 0.8rem; border-bottom: 1px solid var(--border); margin-bottom: 0.6rem; }
            .score-ring { position: relative; width: 52px; height: 52px; flex: none; }
            .score-ring svg { width: 100%; height: 100%; transform: rotate(-90deg); }
            .score-ring .track { fill: none; stroke: var(--border); stroke-width: 7; }
            .score-ring .fill { fill: none; stroke-width: 7; stroke-linecap: round; }
            .score-ring .num { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-family: var(--mono); font-weight: 700; font-size: 0.86rem; }
            .score-banner .headline { font-weight: 700; font-size: 0.92rem; }
            .score-banner .caption { color: var(--muted); font-size: 0.76rem; margin-top: 0.1rem; }

            .header-row { padding: 0.55rem 0; border-bottom: 1px solid var(--border); font-size: 0.82rem; }
            .header-row:last-child { border-bottom: none; }
            .header-row-top { display: flex; align-items: center; justify-content: space-between; gap: 0.6rem; }
            .header-name { font-family: var(--mono); font-weight: 700; }
            .badge { display: inline-flex; align-items: center; font-family: var(--mono); font-size: 0.7rem; padding: 0.18rem 0.5rem; border-radius: 6px; border: 1px solid var(--border); background: var(--surface-2); flex: none; }
            .badge.good { color: var(--good); border-color: color-mix(in srgb, var(--good) 40%, var(--border)); }
            .badge.bad { color: var(--bad); border-color: color-mix(in srgb, var(--bad) 40%, var(--border)); }
            .badge.warn { color: var(--warn); border-color: color-mix(in srgb, var(--warn) 40%, var(--border)); }

            footer { margin-top: 0.9rem; padding-top: 0.7rem; border-top: 1px solid var(--border); text-align: center; font-size: 0.72rem; color: var(--muted-2); font-family: var(--mono); }
            footer a { color: var(--accent); text-decoration: none; }
            footer a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <div class="input-row">
            <div class="url-field">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
                <input type="url" id="urlInput" placeholder="Enter a URL to check">
            </div>
            <button class="analyze" id="analyzeBtn" type="button">Check</button>
        </div>

        <div id="loading"><span class="spinner"></span><span>Checking…</span></div>
        <div id="error"></div>

        <div id="results">
            <div class="score-banner" id="scoreBanner"></div>
            <div id="headerList"></div>
        </div>

        <footer>Powered by <a href="https://webmetadataextractor.com/security-headers-checker" target="_blank" rel="noopener noreferrer">Web Metadata &amp; Contact Extractor</a></footer>

        <script nonce="__CSP_NONCE__">
            const HEADER_ORDER = ["strict_transport_security", "content_security_policy", "x_frame_options", "x_content_type_options", "referrer_policy", "permissions_policy"];
            const HEADER_LABELS = {
                strict_transport_security: "HSTS",
                content_security_policy: "CSP",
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
                const circ = 2 * Math.PI * 22;
                const offset = circ * (1 - score / 100);
                const frag = document.createDocumentFragment();
                const wrap = document.createElement('div');
                wrap.className = 'score-ring';
                wrap.innerHTML = `<svg viewBox="0 0 52 52"><circle class="track" cx="26" cy="26" r="22"></circle><circle class="fill" cx="26" cy="26" r="22" stroke="${color}" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"></circle></svg><div class="num" style="color:${color}">${Math.round(score)}</div>`;
                const info = document.createElement('div');
                const headline = tone === 'good' ? 'Strong headers' : tone === 'warn' ? 'Some headers missing or weak' : 'Weak security headers';
                info.innerHTML = `<div class="headline">${headline}</div><div class="caption">Security score ${Math.round(score)}/100</div>`;
                frag.appendChild(wrap); frag.appendChild(info);
                return frag;
            }

            function headerRows(headers, grades) {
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
                        const b = document.createElement('b'); b.textContent = 'Error: ';
                        const span = document.createElement('span'); span.textContent = data.detail || 'Unknown error.';
                        errBox.appendChild(b); errBox.appendChild(span);
                        errBox.style.display = 'block';
                        return;
                    }

                    document.getElementById('results').style.display = 'block';
                    const banner = document.getElementById('scoreBanner');
                    clearChildren(banner);
                    banner.appendChild(scoreBanner(data.security_score_percentage || 0));

                    const list = document.getElementById('headerList');
                    clearChildren(list);
                    list.appendChild(headerRows(data.security_headers || {}, data.security_header_grades || {}));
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
        </script>
    </body>
    </html>
    """


def render_embed_widget(nonce: str) -> str:
    return EMBED_HTML.replace("__CSP_NONCE__", _esc(nonce))
