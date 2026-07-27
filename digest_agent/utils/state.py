from __future__ import annotations

from typing import TypedDict, List, Dict, Any


class DigestState(TypedDict, total=False):

    raw_items: List[Dict[str, Any]]
    clean_items: List[Dict[str, Any]]
    heuristic_items: List[Dict[str, Any]]
    top_news: List[Dict[str, Any]]
    top_repos: List[Dict[str, Any]]
    top_models: List[Dict[str, Any]]
    summary: str
    email_subject: str
    email_body: str
    status: str
    error: str