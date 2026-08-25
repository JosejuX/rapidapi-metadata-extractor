# LlamaIndex RAG with Clean Markdown

Loads a set of URLs straight into a `VectorStoreIndex` as clean, boilerplate-free
Markdown `Document`s, then answers a question grounded only in those pages. The
point isn't the query — it's that the documents going into the index are already
free of nav menus, cookie banners, and ads, which is normally its own scraping
problem before you ever get to RAG.

## Run it

```bash
pip install llama-index-core llama-index-llms-openai llama-index-embeddings-openai llamaindex-webmetadata-extractor
export WEBMETADATA_API_KEY=your_rapidapi_key   # free tier, no card
export OPENAI_API_KEY=your_openai_key
python rag_pipeline.py
```

Edit `SOURCE_URLS` in `rag_pipeline.py` to point at your own pages.

## What it demonstrates

- `WebMarkdownReader` from
  [`llamaindex-webmetadata-extractor`](https://pypi.org/project/llamaindex-webmetadata-extractor/)
  — a real `BasePydanticReader` returning `Document` objects, not a tools-only
  port of the LangChain/CrewAI packages.
- Per-document metadata (`title`, `word_count`, `source_url`) carried through to
  `response.source_nodes`, so you can show which page actually grounded an answer.
- Swapping `OPENAI_API_KEY` for another provider only requires setting
  `Settings.llm` / `Settings.embed_model` before `build_index()` — the reader
  itself has no LLM dependency.
