"""CrewAI competitor analyzer.

Give it a list of competitor URLs; an agent calls the extraction API on each one
to pull its detected tech stack and public contact/social signals, then writes a
single Markdown comparison table. No manual HTML parsing, no headless browser.

Requires:
    pip install crewai crewai-webmetadata-extractor

Env vars:
    WEBMETADATA_API_KEY   RapidAPI key for the Web Metadata & Contact Extractor API
                           (free tier, no card: https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor)
    OPENAI_API_KEY         or set CREWAI_MODEL to any other LiteLLM-supported model string
"""

from __future__ import annotations

import os

from crewai import Agent, Crew, Task
from crewai_webmetadata_extractor import WebContactsTool, WebMetadataExtractTool

COMPETITOR_URLS = [
    "https://firecrawl.dev",
    "https://www.jina.ai/reader",
    "https://tavily.com",
]

MODEL = os.environ.get("CREWAI_MODEL", "gpt-4o-mini")


def build_crew(urls: list[str]) -> Crew:
    analyst = Agent(
        role="Competitive Intelligence Analyst",
        goal="Profile competitor websites by tech stack and public contact/social presence",
        backstory=(
            "You research competing products for a small API startup. You are precise, "
            "cite only what the tools actually returned, and never invent data you did not see."
        ),
        tools=[WebMetadataExtractTool(), WebContactsTool()],
        llm=MODEL,
        verbose=True,
    )

    task = Task(
        description=(
            "For each of these URLs, call the extraction tool to get its detected tech stack "
            f"and the contacts tool to get public social/contact signals: {', '.join(urls)}. Then "
            "produce a single Markdown table with columns: URL, Detected Tech Stack, Social Profiles "
            "Found, Public Email Found. Use 'none detected' where a tool returned nothing — don't guess."
        ),
        expected_output="A Markdown table comparing every URL on tech stack and public contact signals.",
        agent=analyst,
    )

    return Crew(agents=[analyst], tasks=[task])


if __name__ == "__main__":
    crew = build_crew(COMPETITOR_URLS)
    result = crew.kickoff()
    print(result)
