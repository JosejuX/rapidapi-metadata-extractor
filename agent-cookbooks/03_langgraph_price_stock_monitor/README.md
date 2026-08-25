# LangGraph Price/Stock Monitor

A small `StateGraph` that fetches a page's parsed product data, diffs it against
the last run's snapshot (a local JSON file, no database needed), and only builds
an alert when the price or availability actually changed.

```
fetch_product -> load_previous -> compare --changed--> build_alert -> save_snapshot -> END
                                          \--unchanged----------------^
```

## Run it

```bash
pip install langgraph webmetadata-extractor
export WEBMETADATA_API_KEY=your_rapidapi_key   # free tier, no card
python price_monitor.py
```

Run it again later (e.g. from a cron job) — the second run only alerts if the
price or availability actually changed since the first. Snapshots are written to
`.snapshots/` next to the script.

Optionally set `ANTHROPIC_API_KEY` to have the final alert phrased as one plain-
English sentence instead of the raw templated diff:

```bash
pip install langchain-anthropic
export ANTHROPIC_API_KEY=your_key
```

Edit `WATCHED_URLS` in `price_monitor.py` to point at your own product pages.

## What it demonstrates

- The API's `fields=product_data` query parameter, which returns already-parsed
  `price`/`currency`/`availability`/`brand` instead of raw Schema.org JSON-LD —
  no JSON-LD parsing logic needed in your own code.
- A conditional edge in LangGraph (`compare` branches to either `build_alert` or
  straight to `save_snapshot`) — the deterministic diff never touches an LLM;
  only the human-readable phrasing step optionally does.
- Using the raw `WebMetadataClient` SDK directly instead of a framework-specific
  tool wrapper, for the parts of the API (like `fields=`) that the pre-built
  LangChain tool classes don't expose as separate tools.
