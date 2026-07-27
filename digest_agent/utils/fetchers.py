# from __future__ import annotations

# from datetime import datetime, timezone
# from typing import List, Dict, Any
# from urllib.parse import urljoin

# import feedparser
# import requests
# from bs4 import BeautifulSoup

# USER_AGENT = {"User-Agent": "Mozilla/5.0"}
# TIMEOUT = 20


# def _now_iso() -> str:
#     return datetime.now(timezone.utc).isoformat()


# def _safe_text(value: Any) -> str:
#     if value is None:
#         return ""
#     return str(value).strip()


# def fetch_rss_feed(feed_url: str, source: str, item_type: str) -> List[Dict[str, Any]]:
#     feed = feedparser.parse(feed_url)
#     items = []

#     for entry in feed.entries:
#         title = _safe_text(entry.get("title"))
#         link = _safe_text(entry.get("link"))
#         summary = _safe_text(entry.get("summary") or entry.get("description"))
#         published = _safe_text(entry.get("published") or entry.get("updated"))

#         authors = []
#         for author in entry.get("authors", []):
#             name = getattr(author, "name", None) or author.get("name", "")
#             if name:
#                 authors.append(name)

#         items.append({
#             "source": source,
#             "type": item_type,
#             "title": title,
#             "url": link,
#             "summary": summary,
#             "authors": authors,
#             "published": published or _now_iso(),
#         })

#     return items


# def fetch_arxiv() -> List[Dict[str, Any]]:
#     feed_url = "https://export.arxiv.org/api/query?search_query=cat:cs.AI&sortBy=submittedDate&sortOrder=descending&max_results=5"
#     return fetch_rss_feed(feed_url, source="arxiv", item_type="paper")



# def fetch_fetchrss_feed(feed_url: str, source_name: str, item_type: str = "blog") -> List[Dict[str, Any]]:
#     return fetch_rss_feed(feed_url, source=source_name, item_type=item_type)


# def fetch_all_sources() -> List[Dict[str, Any]]:
#     feed_sources = [
#         ("https://fetchrss.com/feed/1wmmOR9JXAnT1wmqAGE5m3C1.rss", "bair", "blog"),
#         ("https://fetchrss.com/feed/1wmmOR9JXAnT1wmpwg2jO19G.rss", "nvidia_blog", "blog"),
#         ("https://fetchrss.com/feed/1wmmOR9JXAnT1wmptIGxw3wh.rss", "google_deepmind", "blog"),
#         ("https://fetchrss.com/feed/1wmmOR9JXAnT1wmmWvCzaGhe.rss", "huggingface_trending", "model"),
#         ("https://fetchrss.com/feed/1wmmOR9JXAnT1wmmPR3ArBSl.rss", "github_trending", "repo"),
#     ]

#     items: List[Dict[str, Any]] = []

#     try:
#         items.extend(fetch_arxiv())
#     except Exception:
#         pass

#     for feed_url, source_name, item_type in feed_sources:
#         try:
#             items.extend(fetch_fetchrss_feed(feed_url, source_name, item_type))
#         except Exception:
#             continue

#     return items


from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Dict, Any
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright

import feedparser
import requests
from bs4 import BeautifulSoup

USER_AGENT = {"User-Agent": "Mozilla/5.0"}
TIMEOUT = 20

BLOG_RSS_FEEDS = [
    {"source": "openai_news", "type": "blog", "url": "https://openai.com/news/rss.xml"},
    {"source": "google_ai_blog", "type": "blog", "url": "https://blog.google/technology/ai/rss/"},
    {"source": "google_deepmind_blog", "type": "blog", "url": "https://deepmind.google/blog/rss.xml"},
    {"source": "microsoft_research", "type": "blog", "url": "https://www.microsoft.com/en-us/research/feed/"},
    {"source": "nvidia_blog", "type": "blog", "url": "https://blogs.nvidia.com/feed/"},
    {"source": "nvidia_developer_blog", "type": "blog", "url": "https://developer.nvidia.com/blog/feed/"},
    {"source": "huggingface_blog", "type": "blog", "url": "https://huggingface.co/blog/feed.xml"},
    {"source": "apple_ml_research", "type": "blog", "url": "https://machinelearning.apple.com/rss.xml"},
    {"source": "aws_ai_blog", "type": "blog", "url": "https://aws.amazon.com/blogs/ai/feed/"},
    {"source": "techcrunch_ai", "type": "blog", "url": "https://techcrunch.com/category/artificial-intelligence/feed/"},
    {"source": "venturebeat", "type": "blog", "url": "https://venturebeat.com/feed/"},
    {"source": "mit_technology_review_ai", "type": "blog", "url": "https://www.technologyreview.com/topic/artificial-intelligence/feed"},
    {"source": "bair_blog", "type": "blog", "url": "https://bair.berkeley.edu/blog/feed.xml"},
    {"source": "langchain_blog", "type": "blog", "url": "https://blog.langchain.dev/rss/"},
    {"source": "modal_blog", "type": "blog", "url": "https://modal.com/blog/rss.xml"},
    {"source": "replicate_blog", "type": "blog", "url": "https://replicate.com/blog/rss.xml"},
    {"source": "cloudflare_blog", "type": "blog", "url": "https://blog.cloudflare.com/rss/"},
    {"source": "docker_blog", "type": "blog", "url": "https://www.docker.com/blog/feed/"},
    {"source": "amazon_science", "type": "blog", "url": "https://www.amazon.science/latest-news/rss"},
    {"source": "papers_with_code", "type": "blog", "url": "https://paperswithcode.com/rss.xml"},
]

ARXIV_RSS_FEEDS = [
    {"source": "arxiv_cs_ai", "type": "paper", "url": "https://rss.arxiv.org/rss/cs.AI"},
    {"source": "arxiv_cs_lg", "type": "paper", "url": "https://rss.arxiv.org/rss/cs.LG"},
    {"source": "arxiv_cs_cl", "type": "paper", "url": "https://rss.arxiv.org/rss/cs.CL"},
    {"source": "arxiv_cs_cv", "type": "paper", "url": "https://rss.arxiv.org/rss/cs.CV"},
    {"source": "arxiv_cs_ro", "type": "paper", "url": "https://rss.arxiv.org/rss/cs.RO"},
    {"source": "arxiv_cs_ir", "type": "paper", "url": "https://rss.arxiv.org/rss/cs.IR"},
    {"source": "arxiv_stat_ml", "type": "paper", "url": "https://rss.arxiv.org/rss/stat.ML"},
]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def fetch_rss_feed(feed_url: str, source: str, item_type: str, limit: int = 20) -> List[Dict[str, Any]]:
    feed = feedparser.parse(feed_url)
    items: List[Dict[str, Any]] = []

    for entry in feed.entries[:limit]:
        title = _safe_text(entry.get("title"))
        link = _safe_text(entry.get("link"))
        summary = _safe_text(entry.get("summary") or entry.get("description"))
        published = _safe_text(entry.get("published") or entry.get("updated"))

        authors = []
        for author in entry.get("authors", []):
            name = getattr(author, "name", None) or author.get("name", "")
            if name:
                authors.append(name)

        tags = []
        for tag in entry.get("tags", []):
            term = getattr(tag, "term", None) or tag.get("term", "")
            if term:
                tags.append(term)

        items.append({
            "source": source,
            "type": item_type,
            "title": title,
            "url": link,
            "summary": summary,
            "authors": authors,
            "tags": tags,
            "published": published or _now_iso(),
        })

    return items


def fetch_github_trending() -> List[Dict[str, Any]]:
    url = "https://github.com/trending"
    html = requests.get(url, headers=USER_AGENT, timeout=TIMEOUT).text
    soup = BeautifulSoup(html, "html.parser")
    items: List[Dict[str, Any]] = []

    for article in soup.select("article.Box-row")[:10]:
        repo_a = article.select_one("h2 a")
        if not repo_a:
            continue

        href = str(repo_a.get("href") or "")
        if not href:
            continue

        repo_url = urljoin("https://github.com", href)
        title = " ".join(repo_a.get_text(" ", strip=True).split())
        desc = article.select_one("p")
        lang = article.select_one('[itemprop="programmingLanguage"]')
        stars = article.select_one('a[href$="/stargazers"]')

        items.append({
            "source": "github_trending",
            "type": "repo",
            "title": title,
            "url": repo_url,
            "summary": desc.get_text(" ", strip=True) if desc else "",
            "language": lang.get_text(" ", strip=True) if lang else "",
            "stars": stars.get_text(" ", strip=True) if stars else "",
            "published": _now_iso(),
        })

    return items


# def fetch_huggingface_trending() -> List[Dict[str, Any]]:
#     url = "https://huggingface.co/models?sort=trending"
#     html = requests.get(url, headers=USER_AGENT, timeout=TIMEOUT).text
#     soup = BeautifulSoup(html, "html.parser")
#     items: List[Dict[str, Any]] = []
#     seen = set()

#     for a in soup.select('a[href^="/models/"]'):
#         href = str(a.get("href") or "")
#         title = " ".join(a.get_text(" ", strip=True).split())
#         if not title or title in seen:
#             continue

#         seen.add(title)
#         model_url = urljoin("https://huggingface.co", href)
#         parent_text = a.parent.get_text(" ", strip=True) if a.parent else ""

#         items.append({
#             "source": "huggingface_trending",
#             "type": "model",
#             "title": title,
#             "url": model_url,
#             "summary": parent_text[:300] if parent_text else "",
#             "published": _now_iso(),
#         })

#         if len(items) >= 10:
#             break

#     return items

def fetch_huggingface_trending(limit: int = 20) -> List[Dict[str, Any]]:
    url = "https://huggingface.co/models?sort=trending"

    items: List[Dict[str, Any]] = []
    seen = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
            ],
        )

        page = browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/138.0.0.0 Safari/537.36"
            )
        )

        page.goto(url, wait_until="networkidle", timeout=15000)

        # Wait for the model cards
        page.wait_for_selector("article", timeout=7000)

        cards = page.locator("article")

        for i in range(min(cards.count(), limit)):
            card = cards.nth(i)

            try:
                anchor = card.locator("a[href^='/']").first

                href = anchor.get_attribute("href")
                if not href:
                    continue

                model_name = href.strip("/")

                if model_name in seen:
                    continue

                seen.add(model_name)

                title = card.locator("h4").text_content() or model_name

                summary = ""
                try:
                    summary = card.locator("p").first.text_content() or ""
                except:
                    pass

                downloads = ""
                likes = ""

                spans = card.locator("span")

                for j in range(spans.count()):
                    text = (spans.nth(j).text_content() or "").strip()

                    if "download" in text.lower():
                        downloads = text

                    elif "like" in text.lower():
                        likes = text

                items.append(
                    {
                        "source": "huggingface_trending",
                        "type": "model",
                        "title": title.strip(),
                        "url": f"https://huggingface.co{href}",
                        "summary": summary.strip(),
                        "downloads": downloads,
                        "likes": likes,
                        "published": _now_iso(),
                    }
                )

            except Exception:
                continue

        browser.close()

    return items


def fetch_blog_feeds() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for feed in BLOG_RSS_FEEDS:
        try:
            items.extend(fetch_rss_feed(feed["url"], feed["source"], feed["type"], limit=20))
        except Exception:
            continue
    return items


def fetch_arxiv_feeds() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for feed in ARXIV_RSS_FEEDS:
        try:
            items.extend(fetch_rss_feed(feed["url"], feed["source"], feed["type"], limit=20))
        except Exception:
            continue
    return items


def fetch_all_sources() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []

    try:
        items.extend(fetch_blog_feeds())
    except Exception:
        pass

    try:
        items.extend(fetch_arxiv_feeds())
    except Exception:
        pass

    try:
        items.extend(fetch_github_trending())
    except Exception:
        pass

    try:
        items.extend(fetch_huggingface_trending())
    except Exception:
        pass

    return items