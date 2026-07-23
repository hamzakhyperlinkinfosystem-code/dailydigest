from __future__ import annotations
from typing import Dict, Any

from digest_agent.utils.state import DigestState
from .fetchers import fetch_all_sources
from .storage import save_items
from .tools import dedupe_items #, rank_items
# from .summarizer import build_summary
# from .emailer import send_email

def fetch_node(state: DigestState) -> Dict[str, Any]:
    items = fetch_all_sources()
    return {"raw_items": items}

def clean_node(state: DigestState) -> Dict[str, Any]:
    clean = dedupe_items(state.get("raw_items", []))
    save_items(clean)
    return {"clean_items": clean}

# def rank_node(state: DigestState) -> Dict[str, Any]:
#     top = rank_items(state.get("clean_items", []), limit=12)
#     return {"top_items": top}

# def summarize_node(state: DigestState) -> Dict[str, Any]:
#     summary = build_summary(state.get("top_items", []))
#     return {
#         "summary": summary,
#         "email_subject": "Daily AI Digest"
#     }

# def email_node(state: DigestState) -> Dict[str, Any]:
#     body = state.get("summary", "")
#     send_email(state.get("email_subject", "Daily AI Digest"), body)
#     return {"email_body": body, "status": "sent"}