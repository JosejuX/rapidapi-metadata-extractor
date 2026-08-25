from __future__ import annotations

import os
from typing import Any, List, Optional

from llama_index.core.readers.base import BasePydanticReader
from llama_index.core.schema import Document
from pydantic import Field

from webmetadata_extractor import WebMetadataClient
from webmetadata_extractor.exceptions import WebMetadataAPIError


class WebMarkdownReader(BasePydanticReader):
    """Loads one or more URLs as clean, LLM-ready Markdown `Document`s for RAG ingestion.

    Each page's boilerplate (nav, ads, cookie banners) is stripped server-side before
    it reaches this reader, so the resulting `Document.text` is close to ready for
    chunking/embedding as-is.
    """

    is_remote: bool = True
    api_key: Optional[str] = Field(
        default=None,
        description="RapidAPI key. If omitted, reads WEBMETADATA_API_KEY from the environment.",
    )
    skip_errors: bool = Field(
        default=True,
        description="If True, a URL that fails to fetch is skipped instead of raising.",
    )

    @classmethod
    def class_name(cls) -> str:
        return "WebMarkdownReader"

    def _resolved_key(self) -> Optional[str]:
        return self.api_key or os.environ.get("WEBMETADATA_API_KEY")

    def load_data(self, urls: List[str]) -> List[Document]:
        """Fetch each URL and return it as a `Document` with markdown text and page metadata."""
        documents: List[Document] = []
        client = WebMetadataClient(api_key=self._resolved_key())
        try:
            for url in urls:
                try:
                    result: dict[str, Any] = client.markdown(url)
                except WebMetadataAPIError:
                    if self.skip_errors:
                        continue
                    raise
                documents.append(
                    Document(
                        text=result.get("markdown_content", ""),
                        metadata={
                            "source_url": url,
                            "final_url": result.get("final_url", url),
                            "title": result.get("title"),
                            "word_count": result.get("word_count"),
                            "reading_time_minutes": result.get("reading_time_minutes"),
                            "summary_snippet": result.get("summary_snippet"),
                            "top_keywords": result.get("top_keywords", []),
                        },
                    )
                )
        finally:
            client.close()
        return documents
