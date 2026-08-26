# piece-webmetadata-extractor

An [Activepieces](https://www.activepieces.com/) piece for the [Web Metadata, OpenGraph & Contact Extractor API](https://webmetadataextractor.com/) — SEO audits, security-header grading, tech-stack detection, contact extraction, and domain intel for any URL.

Published as a standalone community piece (not part of the core `activepieces` monorepo) — see [Publishing a Piece to Community NPM](https://www.activepieces.com/docs/build-pieces/sharing-pieces/community).

## Actions

- **Security Headers Audit** — grade a URL's HTTP security headers (HSTS, CSP, X-Frame-Options, etc.), 0-100.
- **SEO Audit** — on-page SEO diagnostic: title/description checks, heading structure, image alt coverage.
- **Tech Stack Detector** — fingerprint the CMS/framework/analytics stack behind a URL.
- **Extract Contacts** — pull emails, phone numbers, and social links off a page.
- **Extract Metadata** — title, description, OpenGraph/Twitter Card tags, favicon.
- **Domain Intel** — DNS records and WHOIS info for the domain behind a URL.
- **Custom API Call** — call any other endpoint (Markdown extraction, Schema.org parsing, Links, Batch) directly.

## Authentication

Requires a RapidAPI key for the [Web Metadata, OpenGraph & Contact Extractor API](https://rapidapi.com/josejuanjo.coding/api/web-metadata-and-contact-extractor) (free tier available, no card required).

## Installing in Activepieces

In your Activepieces instance: **Settings → My Pieces → Install Piece**, then enter `piece-webmetadata-extractor`.

## Development

```bash
npm install
npm run build
```
