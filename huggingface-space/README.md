---
title: Web Metadata & Contact Extractor
emoji: 🕸️
colorFrom: orange
colorTo: gray
sdk: gradio
sdk_version: 6.26.0
app_file: app.py
pinned: false
license: mit
short_description: Paste a URL, get SEO/tech-stack/contacts/product data + clean Markdown — no signup
---

**Not currently deployed.** Hugging Face now requires a PRO subscription to host a Gradio/Docker
Space on the free `cpu-basic` tier — this repo has no paid tooling, so the live demo is the static
HTML/JS version in [`../huggingface-space-static/`](../huggingface-space-static/) instead, deployed
at [huggingface.co/spaces/JosejuX/webmetadata-extractor](https://huggingface.co/spaces/JosejuX/webmetadata-extractor).
This Gradio version is fully built and tested (see `app.py`) — kept here in case that policy changes
or a PRO subscription becomes worthwhile later.

Live, no-signup demo of the [Web Metadata, OpenGraph & Contact Extractor API](https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor).

Paste any URL and get back, in one call: SEO/OpenGraph metadata, detected tech stack, public
contacts and social links, Schema.org product data, a security-headers score, and clean,
RAG-ready Markdown.

This Space calls the same unauthenticated `/demo/extract` endpoint that already powers the
live homepage playground — no API key is embedded here, and it's rate-limited per IP the
same way. Get your own free key (1,000 requests/month, no card) from the
[RapidAPI listing](https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor)
for real use.

Source, Python SDK, and LangChain/CrewAI/LlamaIndex tool packages (with working agent
cookbooks):
[`JosejuX/rapidapi-metadata-extractor`](https://github.com/JosejuX/rapidapi-metadata-extractor)
(MIT, open source, self-hostable).
