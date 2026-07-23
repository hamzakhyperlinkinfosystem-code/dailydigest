from __future__ import annotations

from typing import List, Dict, Any
from langchain_huggingface import ChatHuggingFace, HuggingFaceHub  # type: ignore
from langchain_core.messages import HumanMessage, SystemMessage


def build_summary(items: List[Dict[str, Any]]) -> str:
    model = HuggingFaceHub(
        repo_id="meta-llama/Llama-3.2-1B",
        task="text-generation"
    )
    llm = ChatHuggingFace(llm=model)

    text = "\n\n".join(
        f"Source: {i.get('source', '')}\nTitle: {i.get('title', '')}\nURL: {i.get('url', '')}\nSummary: {i.get('summary', '')}"
        for i in items
    )

    messages = [
        SystemMessage(content="You are writing a concise daily AI news digest."),
        HumanMessage(
            content=f"""
Summarize the following items into:
- 1 short overview paragraph.
- Bullet list with each item in the format: title — why it matters.
- Keep it practical and concise.

Items:
{text}
"""
        ),
    ]

    resp = llm.invoke(messages)
    return str(getattr(resp, "content", resp))