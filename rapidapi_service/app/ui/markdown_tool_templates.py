"""Free standalone "URL to Markdown" micro-tool — built on app.ui._tool_shell.

Targets organic queries like "convert webpage to markdown" / "url to markdown" /
"website to markdown for LLM". Backed by GET /tools/api/markdown-check
(app/api/tools_markdown.py).
"""
from html import escape as _esc

from app.ui._tool_shell import ToolPage, render_tool_page

_EXTRA_CSS = """
    .stat-row { display: flex; flex-wrap: wrap; gap: 1.5rem; padding: 1.15rem; border-bottom: 1px solid var(--border); }
    .stat .n { font-family: var(--mono); font-weight: 700; font-size: 1.25rem; color: var(--accent); }
    .stat .k { font-size: 0.74rem; color: var(--muted-2); text-transform: uppercase; letter-spacing: 0.05em; }
    .kw-row { padding: 0.9rem 1.15rem; border-bottom: 1px solid var(--border); display: flex; flex-wrap: wrap; gap: 0.45rem; align-items: center; }
    .kw-row .k { font-size: 0.74rem; color: var(--muted-2); text-transform: uppercase; letter-spacing: 0.05em; margin-right: 0.3rem; }
    .kw { font-family: var(--mono); font-size: 0.78rem; background: var(--surface-2); border: 1px solid var(--border); border-radius: 999px; padding: 0.25rem 0.65rem; color: var(--muted); }
    .md-wrap { padding: 1.15rem; }
    .md-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.6rem; }
    .md-head .k { font-size: 0.74rem; color: var(--muted-2); text-transform: uppercase; letter-spacing: 0.05em; }
    .copy-btn { font-family: var(--sans); font-size: 0.8rem; font-weight: 700; color: var(--text); background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 0.4rem 0.8rem; cursor: pointer; }
    .copy-btn:hover { border-color: var(--accent); color: var(--accent); }
    pre.md { font-family: var(--mono); font-size: 0.8rem; line-height: 1.6; color: var(--text); background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 0.9rem 1rem; margin: 0; max-height: 460px; overflow: auto; white-space: pre-wrap; overflow-wrap: anywhere; }
"""

_RENDER_JS = r"""
    function stat(n, k) {
        const s = document.createElement("div");
        s.className = "stat";
        const nn = document.createElement("div"); nn.className = "n"; nn.textContent = n;
        const kk = document.createElement("div"); kk.className = "k"; kk.textContent = k;
        s.appendChild(nn); s.appendChild(kk);
        return s;
    }

    function renderResult(data) {
        const statRow = document.getElementById("statRow");
        clearChildren(statRow);
        statRow.appendChild(stat(String(data.word_count ?? "—"), "words"));
        statRow.appendChild(stat(String(data.reading_time_minutes ?? "—"), "min read"));
        const md = data.markdown_content || "";
        statRow.appendChild(stat(String(md.length), "markdown chars"));

        const kwRow = document.getElementById("kwRow");
        clearChildren(kwRow);
        const kws = data.top_keywords || [];
        if (kws.length) {
            const k = document.createElement("span"); k.className = "k"; k.textContent = "Keywords";
            kwRow.appendChild(k);
            kws.forEach((w) => {
                const t = document.createElement("span"); t.className = "kw"; t.textContent = w;
                kwRow.appendChild(t);
            });
            kwRow.style.display = "flex";
        } else {
            kwRow.style.display = "none";
        }

        document.getElementById("mdContent").textContent = md;
    }

    document.addEventListener("click", (e) => {
        if (!e.target.closest("#copyBtn")) return;
        const text = document.getElementById("mdContent").textContent;
        const btn = document.getElementById("copyBtn");
        const done = () => { const o = btn.textContent; btn.textContent = "Copied!"; setTimeout(() => { btn.textContent = o; }, 1500); };
        const timeout = (ms) => new Promise((_, rej) => setTimeout(() => rej(new Error("t")), ms));
        Promise.race([navigator.clipboard.writeText(text), timeout(800)]).then(done).catch(() => {
            const r = document.createRange(); r.selectNodeContents(document.getElementById("mdContent"));
            const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
            try { document.execCommand("copy"); } catch (e2) {}
            done();
        });
    });
"""

def _results_inner(data: dict | None) -> str:
    if not data:
        return (
            '<div class="stat-row" id="statRow"></div>'
            '<div class="kw-row" id="kwRow" style="display:none"></div>'
            '<div class="md-wrap">'
            '<div class="md-head"><span class="k">Markdown output</span>'
            '<button class="copy-btn" id="copyBtn" type="button">Copy</button></div>'
            '<pre class="md" id="mdContent"></pre>'
            "</div>"
        )
    md = data.get("markdown_content") or ""
    stats = [
        (str(data.get("word_count", "—")), "words"),
        (str(data.get("reading_time_minutes", "—")), "min read"),
        (str(len(md)), "markdown chars"),
    ]
    stat_html = "".join(
        f'<div class="stat"><div class="n">{_esc(n)}</div><div class="k">{_esc(k)}</div></div>'
        for n, k in stats
    )
    kws = data.get("top_keywords") or []
    if kws:
        kw_html = (
            '<div class="kw-row" id="kwRow"><span class="k">Keywords</span>'
            + "".join(f'<span class="kw">{_esc(str(w))}</span>' for w in kws)
            + "</div>"
        )
    else:
        kw_html = '<div class="kw-row" id="kwRow" style="display:none"></div>'
    return (
        f'<div class="stat-row" id="statRow">{stat_html}</div>'
        f"{kw_html}"
        '<div class="md-wrap"><div class="md-head"><span class="k">Markdown output</span>'
        '<button class="copy-btn" id="copyBtn" type="button">Copy</button></div>'
        f'<pre class="md" id="mdContent">{_esc(md)}</pre></div>'
    )


def build_page(demo_data: dict | None) -> ToolPage:
    page = ToolPage(
        path="/url-to-markdown",
        action_path="/tools/api/markdown-check",
        title="Free URL to Markdown Converter — Clean, LLM-Ready Text From Any Page",
        description="Convert any webpage to clean Markdown: strips nav, ads, scripts and footers and returns just the article text, ready to paste into an LLM or RAG pipeline. Word count, reading time and keywords included. No signup, no card.",
        jsonld_name="Free URL to Markdown Converter",
        jsonld_category="DeveloperApplication",
        h1_html='Turn any webpage into <span class="accent">clean Markdown</span>.',
        sub="Strips the nav, ads, scripts and footer and returns just the readable article text as Markdown — ready to paste into ChatGPT, Claude or a RAG pipeline. With word count, reading time and auto keywords.",
        demo_url="https://en.wikipedia.org/wiki/Markdown",
        presets=[
            ("Wikipedia: Markdown", "https://en.wikipedia.org/wiki/Markdown", "#e0893f"),
            ("blog.rust-lang.org", "https://blog.rust-lang.org", "#4fb08a"),
            ("paulgraham.com/greatwork.html", "https://www.paulgraham.com/greatwork.html", "#b481d9"),
        ],
        loading_text="Fetching and converting to Markdown…",
        cta_text="The Markdown reader is one of nine checks in the full API — SEO audit, tech stack detection, security-header grading, public contacts, and product data, all from the same one HTTP call. Free tier, 1,000 requests/month, no card required.",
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


def render_markdown_tool(nonce: str, demo_data: dict | None = None) -> str:
    return render_tool_page(build_page(demo_data), nonce)
