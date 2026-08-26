# Data Drops — Gumroad listing (draft, not yet published)

Concept from Gemini's second-opinion review: sell finished, enriched datasets as a
"trojan horse" for the API — cheaper to buy the answer than build the pipeline,
and the CSV itself is the pitch for the API underneath it.

## Product 1 (built): YC Summer 2025 — Web Intelligence Snapshot

`yc-summer-2025-web-intelligence.csv` — 24 companies from Y Combinator's public
Summer 2025 batch (source: [yc-oss/api](https://github.com/yc-oss/api), an open
community dataset derived from YC's own public company directory — not scraped
from YC directly). Enriched via our own API's `/api/v1/extract` (real live calls,
run 2026-08-26 — no fabricated fields): title, meta description, detected tech
stack, **founder/contact emails found on the public site**, social profile count,
SEO audit score.

16 of 40 attempted sites failed (dead domain, blocked bot, or timeout) — left out
rather than padded with empty rows. This is the honest yield, not cherry-picked.

**Draft Gumroad listing:**
- **Title:** "YC Summer 2025 Batch — Web Intelligence & Contact Snapshot (24 startups)"
- **Price:** Pay-what-you-want, $0 minimum (per Gemini's suggestion — the goal is
  downloads/leads, not $ from the CSV itself)
- **Description draft:**
  > A ready-to-use spreadsheet of 24 companies from YC's public Summer 2025 batch —
  > title, meta description, detected tech stack, founder emails found on their own
  > site, and an SEO audit score for each. Built with the [Web Metadata & Contact
  > Extractor API](https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor)
  > in one script, zero manual research. Want this for your own list of domains?
  > First 1,000 calls/month are free, no card — [get an API key](https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor).
- **Tags:** yc, startups, leads, prospecting, csv, api

## Not yet done (needs your go-ahead before anything goes live)

1. Confirm the product framing/price above, or adjust.
2. I don't have your Gumroad login — you'd create the listing (or tell me to
   walk you through it live) and upload this CSV.
3. Once live, cross-post the download link to r/SideProject / the same channels
   used for the FastAPI security-starter-kit product.

## Extending this later

Re-run `google-sheets-addon`-style logic against a different YC batch, or a
different public source entirely (e.g. a "Top Shopify stores" list) for
Product 2 — same script, different input JSON.
