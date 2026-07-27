from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import re

SOURCE_WEIGHTS = {
    "openai_news": 10,
    "google_deepmind_blog": 10,
    "google_ai_blog": 9,
    "huggingface_blog": 9,
    "nvidia_blog": 9,
    "nvidia_developer_blog": 9,
    "microsoft_research": 8,
    "apple_ml_research": 8,
    "amazon_science": 8,
    "langchain_blog": 8,
    "papers_with_code": 8,
    "techcrunch_ai": 7,
    "venturebeat": 6,
    "mit_technology_review_ai": 7,
    "github_trending": 8,
    "huggingface_trending": 8,
}

IMPORTANT_KEYWORDS = {
    "gpt":5,
    "chatgpt":5,
    "llm":5,
    "reasoning":5,
    "agent":5,
    "agents":5,
    "multimodal":4,
    "vision":4,
    "video":4,
    "robotics":4,
    "diffusion":4,
    "benchmark":3,
    "transformer":3,
    "rl":3,
    "rlhf":3,
    "open source":3,
    "inference":3,
    "training":3,
    "quantization":3,
    "rag":3,
    "langgraph":3,
    "langchain":3,
}

def freshness_score(date_str):

    try:
        dt = parsedate_to_datetime(date_str)

        days = (datetime.now(timezone.utc)-dt).days

        if days==0:
            return 5
        if days==1:
            return 4
        if days<=3:
            return 3
        if days<=7:
            return 2
        return 0

    except:
        return 0 


def keyword_score(text):

    score=0

    text=text.lower()

    for k,v in IMPORTANT_KEYWORDS.items():

        if k in text:

            score+=v

    return score

def popularity_score(item):

    score=0

    stars=item.get("stars","")

    m=re.search(r"([\d,]+)",stars)

    if m:

        n=int(m.group(1).replace(",",""))

        score+=min(5,n//1000)

    return score

def heuristic_score(item):

    score=0

    score+=SOURCE_WEIGHTS.get(item["source"],5)

    score+=freshness_score(item.get("published",""))

    score+=keyword_score(
        item.get("title","")+" "+
        item.get("summary","")
    )

    score+=popularity_score(item)

    if item.get("summary"):
        score+=2

    if item.get("authors"):
        score+=1

    return score

def heuristic_rank(items):

    for item in items:

        item["heuristic_score"]=heuristic_score(item)

    return sorted(
        items,
        key=lambda x:x["heuristic_score"],
        reverse=True
    )