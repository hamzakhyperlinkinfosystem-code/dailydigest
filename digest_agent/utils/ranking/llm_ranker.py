from __future__ import annotations
import json
import os
from typing import Dict, List, Any
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
import os
from .cache import (
    generate_content_hash,
    get_cached_result,
    save_cached_result,
)
from .prompt import SYSTEM_PROMPT


load_dotenv()

def build_prompt(items: List[Dict[str, Any]], category: str) -> str:

    prompt = f"""
Category: {category}

Below are candidate {category} items.

Rank them according to:

- Technical significance
- Industry impact
- Research novelty
- Engineering usefulness
- Community interest
- Long-term relevance

Return ONLY valid JSON.

Format:

{{
    "selected":[
        {{
            "id":0,
            "score":96,
            "reason":"..."
        }}
    ]
}}

Candidates:

"""

    for idx, item in enumerate(items):

        prompt += f"""

ID: {idx}

Title:
{item.get("title")}

Summary:
{item.get("summary")}

Source:
{item.get("source")}

Published:
{item.get("published")}

URL:
{item.get("url")}

--------------------------------------

"""

    return prompt


# -----------------------------------------------------
# Call HF
# -----------------------------------------------------

def call_llm(prompt: str):

    llm = HuggingFaceEndpoint(
        model="meta-llama/Llama-3.1-8B-Instruct",
        task="text-generation")
    
    chat_Model = ChatHuggingFace(llm=llm)
    response = chat_Model.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]
    )

    if isinstance(response.content, str):
            return response.content

    return json.dumps(response.content)

# -----------------------------------------------------
# Rank Category
# -----------------------------------------------------

def rank_category(
    items: List[Dict[str, Any]],
    category: str,
    top_k: int,
):

    if not items:
        return []

    prompt = build_prompt(items, category)

    output = call_llm(prompt)

    data = json.loads(output)

    ranked = []

    for row in data["selected"]:

        item = items[row["id"]].copy()

        item["llm_score"] = row["score"]

        item["ranking_reason"] = row["reason"]

        save_cached_result(
            item=item,
            llm_score=row["score"],
            ranking_reason=row["reason"],
            response=row,
        )

        ranked.append(item)

    ranked.sort(
        key=lambda x: x["llm_score"],
        reverse=True,
    )

    return ranked[:top_k]


# -----------------------------------------------------
# Cache Loader
# -----------------------------------------------------

def split_cached(items):

    cached = []

    uncached = []

    for item in items:

        result = get_cached_result(item)

        if result:

            obj = item.copy()

            obj["llm_score"] = result["llm_score"]

            obj["ranking_reason"] = result["ranking_reason"]

            cached.append(obj)

        else:

            uncached.append(item)

    return cached, uncached


# -----------------------------------------------------
# Merge Cached + New
# -----------------------------------------------------

def merge_results(
    cached,
    new,
    top_k,
):

    final = cached + new

    final.sort(
        key=lambda x: x["llm_score"],
        reverse=True,
    )

    return final[:top_k]


# -----------------------------------------------------
# Public Function
# -----------------------------------------------------

def llm_rank(items):

    news = [
        i
        for i in items
        if i["type"] in ("blog", "paper")
    ]

    repos = [
        i
        for i in items
        if i["type"] == "repo"
    ]

    models = [
        i
        for i in items
        if i["type"] == "model"
    ]

    news_cached, news_new = split_cached(news)

    repo_cached, repo_new = split_cached(repos)

    model_cached, model_new = split_cached(models)

    ranked_news = merge_results(
        news_cached,
        rank_category(news_new, "news", 10),
        10,
    )

    ranked_repos = merge_results(
        repo_cached,
        rank_category(repo_new, "repositories", 5),
        5,
    )

    ranked_models = merge_results(
        model_cached,
        rank_category(model_new, "models", 5),
        5,
    )

    return {
        "news": ranked_news,
        "repos": ranked_repos,
        "models": ranked_models,
    }