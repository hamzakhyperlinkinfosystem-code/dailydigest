from __future__ import annotations
from typing import Dict, Any

from digest_agent.utils.state import DigestState
from .fetchers import fetch_all_sources
from .storage import save_items
from .tools import dedupe_items
from .ranking.heuristic_ranking_tool import heuristic_rank
from .ranking.llm_ranker import llm_rank
from .summarizer import build_summary
from .emailer import send_email

def fetch_node(state: DigestState) -> Dict[str, Any]:
    items = fetch_all_sources()
    return {"raw_items": items}

def clean_node(state: DigestState) -> Dict[str, Any]:
    clean = dedupe_items(state.get("raw_items", []))
    return {
        "clean_items": clean,
    }

def rank_node(state):

    heuristic_items = heuristic_rank(state.get("clean_items", []))
    ranked = llm_rank(heuristic_items)

    final_items = (
        ranked["news"]
        + ranked["repos"]
        + ranked["models"]
    )

    save_items(final_items)

    return {

        "heuristic_items": heuristic_items,
        "top_news": ranked["news"],
        "top_repos": ranked["repos"],
        "top_models": ranked["models"],

    }

def summarize_node(state: DigestState) -> Dict[str, Any]:
    summary = build_summary(
        state.get("top_news", []),
        state.get("top_repos", []),
        state.get("top_models", [])
    )
    return {
        "summary": summary,
        "email_subject": "Daily AI Digest"
    }

def email_node(state: DigestState) -> Dict[str, Any]:
    body = state.get("summary", "")
    send_email(state.get("email_subject", "Daily AI Digest"), body)
    return {"email_body": body, "status": "sent"}
