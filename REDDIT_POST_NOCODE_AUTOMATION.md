# r/nocode

**Title:** Free no-code template: auto-fill a Google Sheet with a site's tech stack, contacts, and SEO/security score

**Body (plain text):**

Made a Make.com scenario that watches a Google Sheet for new domains and fills in, per row: detected tech stack (WordPress, Shopify, React, etc.), any public emails/phones found on the site, a security-headers score, and an SEO score.

You add a domain to column A, it runs the enrichment automatically, no coding.

Under the hood it's a public API I built (Web Metadata & Contact Extractor) doing the actual page fetch/parse — the Make template just wires it to Sheets with a Watch Rows -> HTTP -> Update Row flow. Free to clone, free API tier (1,000 req/mo, no card).

Public scenario: https://eu1.make.com/public/shared-scenario/fhSgkhCPNYz/integration-google-sheets-http

Useful if you're doing lead research, competitor tracking, or just want a live tech-stack column in a spreadsheet instead of checking each site by hand. Happy to answer questions on how it's wired if anyone wants to adapt it.

---

# r/automation

**Title:** Automated a Google Sheet to enrich itself with tech stack, contacts, and SEO/security scores per domain (Make.com, free template)

**Body (plain text):**

Built a small Make.com automation: Watch New Rows (Google Sheets) -> HTTP call to a metadata-extraction API -> Update Row, writing back detected technologies, public emails/phones, a security-headers score, and an SEO score for whatever domain you put in column A.

Sharing the scenario as a public template in case it's useful to anyone doing lead research, competitor monitoring, or just wants a spreadsheet that keeps itself updated instead of manually checking sites: https://eu1.make.com/public/shared-scenario/fhSgkhCPNYz/integration-google-sheets-http

The API behind it (Web Metadata & Contact Extractor) has a free tier — 1,000 requests/month, no card required — so the whole thing costs nothing to try. Open to feedback on the flow or ideas for what else to enrich per row.
