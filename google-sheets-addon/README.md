# Web Metadata Extractor for Google Sheets

Turn a column of URLs into Title, Meta Description, public emails, tech stack, and an
SEO score — without leaving the spreadsheet. Built on the
[Web Metadata & Contact Extractor API](https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor)
(free tier: 1,000 requests/month, no card).

Aimed at people who *won't* touch an API directly: lead-gen/SDR lists, SEO audits of
competitor domains, agency prospecting sheets.

## Install (2 minutes)

1. Open a Google Sheet (new or existing).
2. **Extensions > Apps Script**. Delete the placeholder code, paste in `Code.gs` from
   this folder. Save (disk icon), then close the Apps Script tab.
   Optional but recommended: in the Apps Script editor, **Project Settings > Show
   "appsscript.json" manifest file**, then replace its contents with
   `appsscript.json` from this folder — keeps the permissions Google asks for
   to the minimum (current sheet only + external requests), so the consent
   screen looks less alarming.
3. Reload the Sheet. A **Metadata Extractor** menu appears next to Help.
4. **Metadata Extractor > Get a free API key** (or grab one directly:
   https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor).
5. **Metadata Extractor > Set RapidAPI Key...** and paste it.

## Use

**Formulas**, usable in any cell:

```
=WME_TITLE(A2)
=WME_DESCRIPTION(A2)
=WME_OGIMAGE(A2)
=WME_EMAILS(A2)
=WME_SOCIALS(A2)
=WME_TECHSTACK(A2)
=WME_SEOSCORE(A2)
```

**Bulk fill**: put URLs in column A, select the range, then
**Metadata Extractor > Fill selected rows** — writes Title/Description/Emails/Tech
Stack/SEO Score into columns B-F in one pass (1 API call per row, not 5).

Results are cached 6h per URL so re-opening the sheet or dragging a formula down
doesn't re-spend your quota.

## Notes

- The API key lives in this Sheet's own script properties — it is never shared with
  anyone who doesn't have edit access to the Sheet.
- On the free RapidAPI tier this comfortably processes ~30 rows/day without hitting
  the monthly cap; heavier lists need a paid tier.
