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