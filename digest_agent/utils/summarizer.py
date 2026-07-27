from __future__ import annotations

from typing import List, Dict, Any
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint  # type: ignore
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
import os

load_dotenv()


def build_summary(items: List[Dict[str, Any]]) -> str:
    model = HuggingFaceEndpoint(
        model="meta-llama/Llama-3.1-8B-Instruct",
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