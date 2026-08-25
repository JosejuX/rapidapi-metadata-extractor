# Agent Cookbooks

Three self-contained, working examples of using the
[Web Metadata, OpenGraph & Contact Extractor API](https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor)
inside real agent/RAG frameworks — CrewAI, LlamaIndex, and LangGraph. Each one
solves a real workflow, not a "hello world" API call:

| Cookbook | Framework | What it does |
|---|---|---|
| [`01_crewai_competitor_analyzer`](01_crewai_competitor_analyzer/) | CrewAI | Profiles a list of competitor URLs by tech stack + public contact/social signals, outputs one Markdown comparison table |
| [`02_llamaindex_rag_clean_markdown`](02_llamaindex_rag_clean_markdown/) | LlamaIndex | Loads pages into a `VectorStoreIndex` as clean, boilerplate-free Markdown instead of raw HTML |
| [`03_langgraph_price_stock_monitor`](03_langgraph_price_stock_monitor/) | LangGraph | Diffs a page's parsed product data against a saved snapshot and alerts only on real price/stock changes |

Each subfolder has its own README with the exact `pip install` and env vars
needed — see `.env.example` in this directory for the full list across all three.
None of these require self-hosting or writing your own HTML parser, tech-stack
fingerprinting, or JSON-LD extraction — that's the part the API does.

Get a free API key (1,000 requests/month, no card) from the
[RapidAPI listing](https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor).
Source and client libraries: [`JosejuX/rapidapi-metadata-extractor`](https://github.com/JosejuX/rapidapi-metadata-extractor).
