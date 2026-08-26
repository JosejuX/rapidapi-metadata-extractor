const API_BASE = "https://webmetadataextractor.com";

const HEADER_ORDER = [
    "strict_transport_security",
    "content_security_policy",
    "x_frame_options",
    "x_content_type_options",
    "referrer_policy",
    "permissions_policy",
];
const HEADER_LABELS = {
    strict_transport_security: "HSTS",
    content_security_policy: "CSP",
    x_frame_options: "X-Frame-Options",
    x_content_type_options: "X-Content-Type-Options",
    referrer_policy: "Referrer-Policy",
    permissions_policy: "Permissions-Policy",
};
const GRADE_TONE = { missing: "bad", weak: "bad", "report-only": "warn", reasonable: "warn", strong: "good" };
const GRADE_LABEL = { missing: "Missing", weak: "Weak", "report-only": "Report-Only", reasonable: "Reasonable", strong: "Strong" };

let currentUrl = null;

function clearChildren(el) {
    while (el.firstChild) el.removeChild(el.firstChild);
}

function show(id, display) {
    document.getElementById(id).style.display = display;
}

function scoreBanner(score) {
    const tone = score >= 80 ? "good" : score >= 50 ? "warn" : "bad";
    const color = tone === "good" ? "var(--good)" : tone === "warn" ? "var(--warn)" : "var(--bad)";
    const circ = 2 * Math.PI * 22;
    const offset = circ * (1 - score / 100);
    const frag = document.createDocumentFragment();

    const wrap = document.createElement("div");
    wrap.className = "score-ring";
    wrap.innerHTML =
        `<svg viewBox="0 0 52 52"><circle class="track" cx="26" cy="26" r="22"></circle>` +
        `<circle class="fill" cx="26" cy="26" r="22" stroke="${color}" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"></circle></svg>` +
        `<div class="num" style="color:${color}">${Math.round(score)}</div>`;

    const info = document.createElement("div");
    const headline = tone === "good" ? "Strong headers" : tone === "warn" ? "Some headers missing or weak" : "Weak security headers";
    const h = document.createElement("div");
    h.className = "headline";
    h.textContent = headline;
    const c = document.createElement("div");
    c.className = "caption";
    c.textContent = `Security score ${Math.round(score)}/100`;
    info.appendChild(h);
    info.appendChild(c);

    frag.appendChild(wrap);
    frag.appendChild(info);
    return frag;
}

function headerRows(headers, grades) {
    const frag = document.createDocumentFragment();
    HEADER_ORDER.forEach((key) => {
        const grade = grades[key] || "missing";
        const tone = GRADE_TONE[grade] || "bad";
        const row = document.createElement("div");
        row.className = "header-row";
        const top = document.createElement("div");
        top.className = "header-row-top";
        const name = document.createElement("span");
        name.className = "header-name";
        name.textContent = HEADER_LABELS[key] || key;
        const badge = document.createElement("span");
        badge.className = "badge " + tone;
        badge.textContent = GRADE_LABEL[grade] || grade;
        top.appendChild(name);
        top.appendChild(badge);
        row.appendChild(top);
        frag.appendChild(row);
    });
    return frag;
}

function showError(message) {
    const errBox = document.getElementById("error");
    clearChildren(errBox);
    const b = document.createElement("b");
    b.textContent = "Error: ";
    const span = document.createElement("span");
    span.textContent = message;
    errBox.appendChild(b);
    errBox.appendChild(span);
    show("error", "block");
}

async function runCheck(url) {
    show("error", "none");
    show("results", "none");
    show("loading", "flex");
    document.getElementById("recheckBtn").disabled = true;

    try {
        const res = await fetch(`${API_BASE}/tools/api/security-check?url=${encodeURIComponent(url)}`);
        const data = await res.json();
        show("loading", "none");
        document.getElementById("recheckBtn").disabled = false;

        if (!res.ok) {
            showError(data.detail || "Unknown error.");
            return;
        }

        show("results", "block");
        const banner = document.getElementById("scoreBanner");
        clearChildren(banner);
        banner.appendChild(scoreBanner(data.security_score_percentage || 0));

        const list = document.getElementById("headerList");
        clearChildren(list);
        list.appendChild(headerRows(data.security_headers || {}, data.security_header_grades || {}));
    } catch (err) {
        show("loading", "none");
        document.getElementById("recheckBtn").disabled = false;
        showError(err.message || "Connection error.");
    }
}

async function init() {
    let tabs;
    try {
        tabs = await browser.tabs.query({ active: true, currentWindow: true });
    } catch (err) {
        tabs = await new Promise((resolve) => chrome.tabs.query({ active: true, currentWindow: true }, resolve));
    }

    const tab = tabs && tabs[0];
    const url = tab && tab.url;

    if (!url || !/^https?:\/\//i.test(url)) {
        document.getElementById("pageUrl").textContent = "No page open";
        show("unsupported", "block");
        document.getElementById("recheckBtn").disabled = true;
        return;
    }

    currentUrl = url;
    document.getElementById("pageUrl").textContent = url;
    runCheck(currentUrl);
}

document.getElementById("recheckBtn").addEventListener("click", () => {
    if (currentUrl) runCheck(currentUrl);
});

init();
