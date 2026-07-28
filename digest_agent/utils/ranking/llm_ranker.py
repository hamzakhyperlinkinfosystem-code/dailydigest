from __future__ import annotations
import json
import re
from typing import Dict, List, Any
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

from .prompt import SYSTEM_PROMPT
from .schema import RankedItems

load_dotenv()

def build_prompt(news: List[Dict[str, Any]], repos: List[Dict[str, Any]], models: List[Dict[str, Any]]) -> str:
    prompt = "Below are the top candidate items in three categories: news, repos, and models.\n\n"
    
    def _truncate(text):
        text = str(text or "")
        return text[:200] + "..." if len(text) > 200 else text

    prompt += "--- NEWS ---\n"
    for idx, item in enumerate(news):
        prompt += f"ID: {idx}\nTitle: {item.get('title')}\nSummary: {_truncate(item.get('summary'))}\n\n"
        
    prompt += "--- REPOS ---\n"
    for idx, item in enumerate(repos):
        prompt += f"ID: {idx}\nTitle: {item.get('title')}\nSummary: {_truncate(item.get('summary'))}\n\n"
        
    prompt += "--- MODELS ---\n"
    for idx, item in enumerate(models):
        prompt += f"ID: {idx}\nTitle: {item.get('title')}\nSummary: {_truncate(item.get('summary'))}\n\n"

    return prompt


def call_llm(prompt: str) -> str:
    # llm = HuggingFaceEndpoint(
    #     model="meta-llama/Llama-3.1-8B-Instruct",
    #     task="text-generation",
    # )
    
    # chat_model = ChatHuggingFace(llm=llm)
    llm = ChatOllama(
        model="llama3.1"
    ).bind(format="json")
    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]
    )

    if isinstance(response.content, str):
        return response.content
    return json.dumps(response.content)


def parse_llm_output(output: str) -> Dict[str, List[int]]:
    default_res = {"top_news": [], "top_repos": [], "top_models": []}
    
    match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', output, re.DOTALL)
    if match:
        output_to_parse = match.group(1)
    else:
        output_to_parse = output
        
    try:
        data = json.loads(output_to_parse)
        return {
            "top_news": data.get("top_news", []),
            "top_repos": data.get("top_repos", []),
            "top_models": data.get("top_models", [])
        }
    except json.JSONDecodeError:
        try:
            news_match = re.search(r'"top_news"\s*:\s*\[(.*?)\]', output_to_parse)
            repos_match = re.search(r'"top_repos"\s*:\s*\[(.*?)\]', output_to_parse)
            models_match = re.search(r'"top_models"\s*:\s*\[(.*?)\]', output_to_parse)
            
            def extract_ints(match_obj):
                if not match_obj: return []
                return [int(x.strip()) for x in match_obj.group(1).split(',') if x.strip().isdigit()]
                
            return {
                "top_news": extract_ints(news_match),
                "top_repos": extract_ints(repos_match),
                "top_models": extract_ints(models_match)
            }
        except Exception:
            return default_res


def llm_rank(items: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    news = [i for i in items if i.get("type") in ("blog", "paper", "news")]
    repos = [i for i in items if i.get("type") == "repo"]
    models = [i for i in items if i.get("type") == "model"]
    
    news_candidates = news[:15]
    repos_candidates = repos[:10]
    models_candidates = models[:10]
    
    if not items:
        return {"news": [], "repos": [], "models": []}
        
    prompt = build_prompt(news_candidates, repos_candidates, models_candidates)
    output = call_llm(prompt)
    parsed = parse_llm_output(output)
    
    def safe_get_items(candidates, indices):
        selected = []
        for idx in indices:
            if 0 <= idx < len(candidates):
                selected.append(candidates[idx])
        return selected

    def enforce_limits(selected, candidates, count):
        unique = []
        seen = set()
        for item in selected:
            url = item.get("url")
            if url not in seen:
                unique.append(item)
                seen.add(url)
                
        unique = unique[:count]
        
        for item in candidates:
            if len(unique) >= count:
                break
            url = item.get("url")
            if url not in seen:
                unique.append(item)
                seen.add(url)
                
        return unique

    final_news = enforce_limits(safe_get_items(news_candidates, parsed["top_news"]), news_candidates, 10)
    final_repos = enforce_limits(safe_get_items(repos_candidates, parsed["top_repos"]), repos_candidates, 5)
    final_models = enforce_limits(safe_get_items(models_candidates, parsed["top_models"]), models_candidates, 5)

    return {
        "news": final_news,
        "repos": final_repos,
        "models": final_models,
    }