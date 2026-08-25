"""LangGraph price/stock monitor.

Pulls a page's already-parsed product data (price, currency, availability) via
the API's `product_data` field, diffs it against the last recorded snapshot, and
only builds an alert when something actually changed. The diff itself needs no
LLM call at all — an LLM is used only to phrase the final alert as one short
sentence, and only if you've configured one.

Requires:
    pip install langgraph webmetadata-extractor
    # optional, only for the LLM-phrased alert:
    pip install langchain-anthropic

Env vars:
    WEBMETADATA_API_KEY   RapidAPI key for the Web Metadata & Contact Extractor API
                           (free tier, no card: https://rapidapi.com/josejuanjocoding/api/web-metadata-and-contact-extractor)
    ANTHROPIC_API_KEY     optional — if unset, alerts use a plain templated message
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional, TypedDict

from langgraph.graph import END, StateGraph
from webmetadata_extractor import WebMetadataClient

SNAPSHOT_DIR = Path(__file__).parent / ".snapshots"
WATCHED_URLS = ["https://example.com/some-product-page"]

TRACKED_FIELDS = ("price", "currency", "availability")


class MonitorState(TypedDict):
    url: str
    product: Optional[dict]
    previous: Optional[dict]
    changed: bool
    alert: Optional[str]


def _snapshot_path(url: str) -> Path:
    SNAPSHOT_DIR.mkdir(exist_ok=True)
    safe_name = url.replace("://", "_").replace("/", "_")
    return SNAPSHOT_DIR / f"{safe_name}.json"


def fetch_product(state: MonitorState) -> MonitorState:
    client = WebMetadataClient(api_key=os.environ.get("WEBMETADATA_API_KEY"))
    try:
        result = client.extract(state["url"], fields="product_data")
    finally:
        client.close()
    state["product"] = result.get("product_data")
    return state


def load_previous(state: MonitorState) -> MonitorState:
    path = _snapshot_path(state["url"])
    state["previous"] = json.loads(path.read_text()) if path.exists() else None
    return state


def compare(state: MonitorState) -> MonitorState:
    current, previous = state["product"], state["previous"]
    if current is None:
        state["changed"] = False
    elif previous is None:
        state["changed"] = True  # first time we've seen this page — treat as a baseline alert
    else:
        state["changed"] = any(current.get(f) != previous.get(f) for f in TRACKED_FIELDS)
    return state


def route_after_compare(state: MonitorState) -> str:
    return "changed" if state["changed"] else "unchanged"


def _diff(field: str, current: dict, previous: Optional[dict]) -> str:
    old = previous.get(field) if previous else "unknown"
    return f"{field} {old} -> {current.get(field)}"


def build_alert(state: MonitorState) -> MonitorState:
    current, previous = state["product"], state["previous"]
    assert current is not None, "build_alert should only run when a product was fetched"
    template = state["url"] + ": " + ", ".join(_diff(f, current, previous) for f in TRACKED_FIELDS)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        state["alert"] = template
        return state

    from langchain_anthropic import ChatAnthropic

    llm = ChatAnthropic(model="claude-3-5-haiku-20241022")
    phrased = llm.invoke(
        "Rewrite this price/stock change as one short, plain-English sentence for a "
        f"Slack alert. Do not invent numbers beyond what's given: {template}"
    )
    state["alert"] = phrased.content
    return state


def save_snapshot(state: MonitorState) -> MonitorState:
    if state["product"] is not None:
        _snapshot_path(state["url"]).write_text(json.dumps(state["product"]))
    return state


def build_graph():
    graph = StateGraph(MonitorState)
    graph.add_node("fetch_product", fetch_product)
    graph.add_node("load_previous", load_previous)
    graph.add_node("compare", compare)
    graph.add_node("build_alert", build_alert)
    graph.add_node("save_snapshot", save_snapshot)

    graph.set_entry_point("fetch_product")
    graph.add_edge("fetch_product", "load_previous")
    graph.add_edge("load_previous", "compare")
    graph.add_conditional_edges(
        "compare", route_after_compare, {"changed": "build_alert", "unchanged": "save_snapshot"}
    )
    graph.add_edge("build_alert", "save_snapshot")
    graph.add_edge("save_snapshot", END)

    return graph.compile()


if __name__ == "__main__":
    app = build_graph()
    for url in WATCHED_URLS:
        final_state = app.invoke(
            {"url": url, "product": None, "previous": None, "changed": False, "alert": None}
        )
        print(final_state["alert"] or f"No change detected for {url}.")
