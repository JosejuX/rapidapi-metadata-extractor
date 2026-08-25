"""LlamaIndex RAG pipeline fed with clean Markdown instead of raw HTML.

Nav bars, cookie banners, and ads are stripped server-side before the page ever
reaches your index, so there's no boilerplate for the chunker to accidentally
embed and no "Accept all cookies" text polluting your retrieval results.

Requires:
    pip install llama-index-core llama-index-llms-openai llama-index-embeddings-openai \
        llamaindex-webmetadata-extractor

Env vars:
    WEBMETADATA_API_KEY   RapidAPI key for the Web Metadata & Contact Extractor API
                           (free tier, no card: https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor)
    OPENAI_API_KEY         used for embeddings + the query LLM by default — swap
                           Settings.llm / Settings.embed_model for another provider
"""

from __future__ import annotations

from llama_index.core import VectorStoreIndex
from llamaindex_webmetadata_extractor import WebMarkdownReader

SOURCE_URLS = [
    "https://docs.crewai.com/introduction",
    "https://python.langchain.com/docs/introduction/",
]


def build_index(urls: list[str]) -> VectorStoreIndex:
    documents = WebMarkdownReader().load_data(urls)
    if not documents:
        raise RuntimeError("No documents fetched — check WEBMETADATA_API_KEY and the URLs above.")
    return VectorStoreIndex.from_documents(documents)


if __name__ == "__main__":
    index = build_index(SOURCE_URLS)
    query_engine = index.as_query_engine()

    question = "Based only on these pages, what problem does each framework solve?"
    response = query_engine.query(question)
    print(response)

    print("\nSources used:")
    for node in response.source_nodes:
        meta = node.metadata
        print(f"- {meta.get('title')} ({meta.get('source_url')}, {meta.get('word_count')} words)")
