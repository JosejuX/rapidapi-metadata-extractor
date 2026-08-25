"""Public, no-signup demo of the Web Metadata, OpenGraph & Contact Extractor API.

Paste a URL, get back SEO metadata, detected tech stack, public contacts,
Schema.org product data, a security-headers score, and clean RAG-ready
Markdown — all from one API call, no key required.

Calls the same unauthenticated, per-IP-rate-limited `/demo/extract` endpoint
that already powers the live homepage playground at
rapidapi-metadata-extractor.onrender.com — not a real API key, so nothing
secret is shipped in this public Space.
"""

from __future__ import annotations

import gradio as gr
import requests

DEMO_ENDPOINT = "https://rapidapi-metadata-extractor.onrender.com/demo/extract"
REQUEST_TIMEOUT = 30
MARKDOWN_PREVIEW_CHARS = 1500

EXAMPLE_URLS = [
    "https://techcrunch.com",
    "https://en.wikipedia.org/wiki/Web_scraping",
    "https://www.scrapingcourse.com/ecommerce/product/abominable-hoodie/",
]


def _empty_outputs(message: str):
    note = f"_{message}_"
    return note, note, note, note, note, {}


def analyze(url: str):
    url = (url or "").strip()
    if not url:
        return _empty_outputs("Paste a URL above and click Analyze.")

    try:
        response = requests.get(DEMO_ENDPOINT, params={"url": url}, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as exc:
        return _empty_outputs(f"Request failed: {exc}")

    if response.status_code == 429:
        return _empty_outputs(
            "This shared demo is rate-limited per IP and just hit that limit — wait a minute and try again. "
            "Your own API key (free tier, no card) has its own separate quota: "
            "https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor"
        )
    if not response.ok:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        return _empty_outputs(f"API returned {response.status_code}: {detail}")

    data = response.json()

    overview = (
        f"**{data['metadata'].get('title') or '(no title found)'}**\n\n"
        f"{data['metadata'].get('description') or '_no description found_'}\n\n"
        f"| | |\n|---|---|\n"
        f"| Final URL | {data.get('final_url')} |\n"
        f"| Status | {data.get('status_code')} |\n"
        f"| Response time | {data.get('execution_time_ms', 0):.0f} ms |\n"
        f"| SEO score | {data.get('seo_score_percentage', 0):.0f}% |\n"
        f"| Security headers score | {data.get('security_score_percentage', 0):.0f}% |\n"
        f"| Language | {data['metadata'].get('language') or 'unknown'} |\n"
    )

    techs = data.get("detected_technologies") or []
    tech_md = (
        "**Detected tech stack:**\n\n" + "\n".join(f"- {t}" for t in techs)
        if techs
        else "_No technology signatures detected on this page._"
    )

    emails = data.get("contacts", {}).get("emails", [])
    phones = data.get("contacts", {}).get("phones", [])
    socials = {k: v for k, v in (data.get("social_links") or {}).items() if v}
    contacts_lines = []
    if emails:
        contacts_lines.append("**Emails:** " + ", ".join(emails))
    if phones:
        contacts_lines.append("**Phones:** " + ", ".join(phones))
    if socials:
        contacts_lines.append(
            "**Social profiles:**\n" + "\n".join(f"- [{k}]({v})" for k, v in socials.items())
        )
    contacts_md = "\n\n".join(contacts_lines) if contacts_lines else "_No public contact signals found on this page._"

    product = data.get("product_data")
    if product:
        rows = "\n".join(f"| {k} | {v} |" for k, v in product.items() if v is not None)
        product_md = f"**Schema.org product data found:**\n\n| Field | Value |\n|---|---|\n{rows}"
    else:
        product_md = "_No Schema.org Product data found on this page (this endpoint parses real JSON-LD, it doesn't guess)._"

    markdown_content = data.get("markdown_content") or ""
    preview = markdown_content[:MARKDOWN_PREVIEW_CHARS]
    if len(markdown_content) > MARKDOWN_PREVIEW_CHARS:
        preview += f"\n\n… ({data.get('word_count', 0)} words, {data.get('reading_time_minutes', 0):.1f} min read total, truncated for this preview)"
    markdown_md = (
        f"**Clean, RAG-ready Markdown** ({data.get('word_count', 0)} words, "
        f"{data.get('reading_time_minutes', 0):.1f} min read):\n\n```markdown\n{preview}\n```"
        if markdown_content
        else "_No main article content extracted from this page._"
    )

    return overview, tech_md, contacts_md, product_md, markdown_md, data


with gr.Blocks(title="Web Metadata & Contact Extractor") as demo:
    gr.Markdown(
        "# Web Metadata, OpenGraph & Contact Extractor\n"
        "Paste any URL. One call returns SEO metadata, detected tech stack, public contacts, "
        "Schema.org product data, a security-headers score, and clean Markdown for RAG — "
        "no signup, no API key.\n\n"
        "Anti-SSRF hardened (DNS resolved once, IP validated against private/loopback/cloud-metadata "
        "ranges, connection pinned). This demo shares one rate-limited endpoint across every visitor — "
        "get your own free key (1,000 requests/month, no card) from the "
        "[RapidAPI listing](https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor) "
        "for real use."
    )

    with gr.Row():
        url_input = gr.Textbox(
            label="URL to analyze",
            placeholder="https://example.com",
            scale=4,
        )
        analyze_btn = gr.Button("Analyze", variant="primary", scale=1)

    gr.Examples(examples=EXAMPLE_URLS, inputs=url_input)

    with gr.Tabs():
        with gr.Tab("Overview"):
            overview_out = gr.Markdown()
        with gr.Tab("Tech Stack"):
            tech_out = gr.Markdown()
        with gr.Tab("Contacts & Social"):
            contacts_out = gr.Markdown()
        with gr.Tab("Product Data (Schema.org)"):
            product_out = gr.Markdown()
        with gr.Tab("Clean Markdown"):
            markdown_out = gr.Markdown()
        with gr.Tab("Raw JSON"):
            json_out = gr.JSON()

    gr.Markdown(
        "---\n"
        "Built on [`rapidapi-metadata-extractor`](https://github.com/JosejuX/rapidapi-metadata-extractor) "
        "(MIT, open source, self-hostable). Python SDK on "
        "[PyPI](https://pypi.org/project/webmetadata-extractor/), plus LangChain, CrewAI, and LlamaIndex "
        "tool packages with [working agent cookbooks]"
        "(https://github.com/JosejuX/rapidapi-metadata-extractor/tree/main/agent-cookbooks)."
    )

    outputs = [overview_out, tech_out, contacts_out, product_out, markdown_out, json_out]
    analyze_btn.click(fn=analyze, inputs=url_input, outputs=outputs)
    url_input.submit(fn=analyze, inputs=url_input, outputs=outputs)


if __name__ == "__main__":
    demo.launch()
