from __future__ import annotations
from typing import List, Dict, Any

def dedupe_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    clean = []
    for item in items:
        key = (item.get("source", ""), item.get("url", ""))
        if key in seen:
            continue
        seen.add(key)
        clean.append(item)
    return clean

def rank_items(items: List[Dict[str, Any]], limit: int = 12) -> List[Dict[str, Any]]:
    def score(item):
        s = 0
        title = (item.get("title") or "").lower()
        summary = (item.get("summary") or "").lower()
        if "ai" in title or "llm" in title or "model" in title:
            s += 2
        if item.get("source") == "arxiv":
            s += 2
        if item.get("source") == "huggingface":
            s += 1
        if len(title) > 0:
            s += 1
        if len(summary) > 0:
            s += 1
        return s
    return sorted(items, key=score, reverse=True)[:limit]