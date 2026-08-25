# CrewAI Competitor Analyzer

A single agent that profiles a list of competitor URLs — detected tech stack plus
public contact/social signals — and writes the result as one Markdown comparison
table. Replaces writing your own `requests` + `BeautifulSoup` scraper and tech-stack
fingerprinting logic with two pre-built CrewAI tools.

## Run it

```bash
pip install crewai crewai-webmetadata-extractor
export WEBMETADATA_API_KEY=your_rapidapi_key   # free tier, no card
export OPENAI_API_KEY=your_openai_key          # or set CREWAI_MODEL to another provider
python competitor_analyzer.py
```

Edit `COMPETITOR_URLS` in `competitor_analyzer.py` to point at your own competitors.

## What it demonstrates

- `WebMetadataExtractTool` and `WebContactsTool` from
  [`crewai-webmetadata-extractor`](https://pypi.org/project/crewai-webmetadata-extractor/)
  handed straight to an `Agent` — no custom tool-wrapping code needed.
- CrewAI's `{urls}` task-description interpolation, filled via `crew.kickoff(inputs=...)`.
- A task instructed to only report what the tools actually returned, not to
  hallucinate missing fields.
