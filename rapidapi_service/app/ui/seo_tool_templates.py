"""Free standalone "Website SEO Audit" micro-tool — built on app.ui._tool_shell.

Targets organic queries like "free seo audit tool" / "check seo of a website".
Backed by GET /tools/api/seo-check (app/api/tools_seo.py).
"""
from html import escape as _esc

from app.ui._tool_shell import ToolPage, render_tool_page, score_ring_inner

_SEVERITY_LABEL = {"critical": "Critical", "important": "Important", "minor": "Minor"}

_EXTRA_CSS = """
    .sev { font-family: var(--mono); font-size: 0.68rem; letter-spacing: 0.05em; text-transform: uppercase; color: var(--muted-2); }
    .check-row { display: flex; align-items: flex-start; gap: 0.7rem; padding: 0.7rem 0; border-bottom: 1px solid var(--border); }
    .check-row:last-child { border-bottom: none; }
    .check-mark { font-family: var(--mono); font-weight: 700; flex: none; width: 1.1rem; text-align: center; }
    .check-mark.ok { color: var(--good); }
    .check-mark.warn { color: var(--warn); }
    .check-body { flex: 1; min-width: 0; }
    .check-text { font-size: 0.88rem; }
"""

_RENDER_JS = r"""
    const SEV_LABEL = { critical: "Critical", important: "Important", minor: "Minor" };
    function seoHeadline(s) { return s >= 80 ? "Strong on-page SEO" : s >= 50 ? "Some SEO issues to fix" : "Significant SEO gaps"; }
    function seoCaption(s) { return s >= 80 ? "Most of the 14 checks pass." : s >= 50 ? "Several checks need attention." : "Most checks are failing or warning."; }

    function scoreRingInner(score) {
        const tone = score >= 80 ? "good" : score >= 50 ? "warn" : "bad";
        const color = tone === "good" ? "var(--good)" : tone === "warn" ? "var(--warn)" : "var(--bad)";
        const circ = 2 * Math.PI * 34;
        const offset = circ * (1 - score / 100);
        const wrap = document.createElement("div");
        wrap.className = "score-ring";
        wrap.innerHTML = `<svg viewBox="0 0 80 80"><circle class="track" cx="40" cy="40" r="34"></circle><circle class="fill" cx="40" cy="40" r="34" stroke="${color}" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"></circle></svg><div class="num" style="color:${color}">${Math.round(score)}</div>`;
        const info = document.createElement("div");
        info.innerHTML = `<div class="label">SEO score</div><div class="headline"></div><div class="caption"></div>`;
        info.querySelector(".headline").textContent = seoHeadline(score);
        info.querySelector(".caption").textContent = seoCaption(score);
        const frag = document.createDocumentFragment();
        frag.appendChild(wrap); frag.appendChild(info);
        return frag;
    }

    function checkRows(checks) {
        const frag = document.createDocumentFragment();
        checks.forEach((c) => {
            const row = document.createElement("div");
            row.className = "check-row";
            const mark = document.createElement("span");
            mark.className = "check-mark " + (c.passed ? "ok" : "warn");
            mark.textContent = c.passed ? "✓" : "!";
            row.appendChild(mark);
            const body = document.createElement("div");
            body.className = "check-body";
            const text = document.createElement("div");
            text.className = "check-text";
            text.textContent = c.evidence || c.check;
            const sev = document.createElement("div");
            sev.className = "sev";
            sev.textContent = SEV_LABEL[c.severity] || c.severity || "";
            body.appendChild(text); body.appendChild(sev);
            row.appendChild(body);
            frag.appendChild(row);
        });
        return frag;
    }

    function renderResult(data) {
        const banner = document.getElementById("scoreBanner");
        clearChildren(banner);
        banner.appendChild(scoreRingInner(Number(data.seo_score_percentage) || 0));
        const list = document.getElementById("checkList");
        clearChildren(list);
        const checks = data.checks || [];
        if (checks.length) {
            list.appendChild(checkRows(checks));
        } else {
            const note = document.createElement("div");
            note.className = "empty-note";
            note.textContent = "No individual checks were returned for this page.";
            list.appendChild(note);
        }
    }
"""


def _check_rows_html(checks: list) -> str:
    rows = []
    for c in checks:
        passed = bool(c.get("passed"))
        rows.append(
            '<div class="check-row">'
            f'<span class="check-mark {"ok" if passed else "warn"}">{"✓" if passed else "!"}</span>'
            '<div class="check-body">'
            f'<div class="check-text">{_esc(str(c.get("evidence") or c.get("check") or ""))}</div>'
            f'<div class="sev">{_esc(str(_SEVERITY_LABEL.get(c.get("severity", ""), c.get("severity", ""))))}</div>'
            "</div></div>"
        )
    return "".join(rows) or '<div class="empty-note">No individual checks were returned for this page.</div>'


def _results_inner(data: dict | None) -> str:
    if not data:
        return (
            '<div class="score-banner" id="scoreBanner"></div>'
            '<div class="rows" id="checkList"></div>'
        )
    score = data.get("seo_score_percentage") or 0
    headline = (
        "Strong on-page SEO" if score >= 80
        else "Some SEO issues to fix" if score >= 50
        else "Significant SEO gaps"
    )
    caption = (
        "Most of the 14 checks pass." if score >= 80
        else "Several checks need attention." if score >= 50
        else "Most checks are failing or warning."
    )
    return (
        f'<div class="score-banner" id="scoreBanner">{score_ring_inner(score, headline, caption, "SEO score")}</div>'
        f'<div class="rows" id="checkList">{_check_rows_html(data.get("seo_checks") or [])}</div>'
    )


def build_page(demo_data: dict | None) -> ToolPage:
    page = ToolPage(
        path="/website-seo-audit",
        action_path="/tools/api/seo-check",
        title="Free Website SEO Audit — 14-Point On-Page Check",
        description="Run a free 14-point on-page SEO audit of any URL: title tag, meta description, canonical, H1, OpenGraph, image ALT coverage, indexability, structured data and more, each graded by severity. No signup, no card.",
        jsonld_name="Free Website SEO Audit",
        jsonld_category="BusinessApplication",
        h1_html='Audit any page’s <span class="accent">on-page SEO</span> for free.',
        sub="14 checks in one pass — title, meta description, canonical, H1, OpenGraph image, image ALT coverage, indexability, Twitter Card, structured data and more, each graded critical / important / minor.",
        demo_url="https://stripe.com",
        presets=[
            ("stripe.com", "https://stripe.com", "#e0893f"),
            ("news.ycombinator.com", "https://news.ycombinator.com", "#4fb08a"),
            ("wikipedia.org", "https://wikipedia.org", "#b481d9"),
        ],
        loading_text="Running the 14-point audit in real time…",
        cta_text="The SEO audit is one of nine checks in the full API — tech stack detection, security-header grading, public contacts, product data, and AI-ready Markdown, all from the same one HTTP call. Free tier, 1,000 requests/month, no card required.",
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


def render_seo_tool(nonce: str, demo_data: dict | None = None) -> str:
    return render_tool_page(build_page(demo_data), nonce)
