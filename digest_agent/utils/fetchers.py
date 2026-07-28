from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import List, Dict, Any
from urllib.parse import urljoin
from playwright.async_api import async_playwright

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


async def fetch_rss_feed(feed_url: str, source: str, item_type: str, limit: int = 5) -> List[Dict[str, Any]]:
    def _fetch():
        try:
            resp = requests.get(feed_url, headers=USER_AGENT, timeout=TIMEOUT)
            return feedparser.parse(resp.content)
        except Exception:
            return None

    feed = await asyncio.to_thread(_fetch)
    if not feed:
        return []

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


async def fetch_github_trending() -> List[Dict[str, Any]]:
    url = "https://github.com/trending"
    items: List[Dict[str, Any]] = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
            ],
        )
        page = await browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/138.0.0.0 Safari/537.36"
            )
        )
        
        try:
            await page.goto(url, wait_until="networkidle", timeout=10000)
            await page.wait_for_selector("article.Box-row", timeout=5000)
            html = await page.content()
            soup = BeautifulSoup(html, "html.parser")
            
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
        except Exception:
            pass
        finally:
            await browser.close()

    return items


async def fetch_huggingface_trending(limit: int = 10) -> List[Dict[str, Any]]:
    url = "https://huggingface.co/models?sort=trending"
    items: List[Dict[str, Any]] = []
    seen = set()

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
            ],
        )

        page = await browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/138.0.0.0 Safari/537.36"
            )
        )
        
        try:
            await page.goto(url, wait_until="networkidle", timeout=10000)
            await page.wait_for_selector("article", timeout=5000)

            cards = page.locator("article")
            count = await cards.count()

            for i in range(min(count, limit)):
                card = cards.nth(i)

                try:
                    anchor = card.locator("a[href^='/']").first

                    href = await anchor.get_attribute("href")
                    if not href:
                        continue

                    model_name = href.strip("/")

                    if model_name in seen:
                        continue

                    seen.add(model_name)

                    title = await card.locator("h4").text_content()
                    title = title or model_name

                    summary = ""
                    try:
                        p_locator = card.locator("p").first
                        if await p_locator.count() > 0:
                            summary = await p_locator.text_content(timeout=1000)
                            summary = summary or ""
                    except:
                        pass

                    downloads = ""
                    likes = ""

                    spans = card.locator("span")
                    span_count = await spans.count()

                    for j in range(span_count):
                        text = await spans.nth(j).text_content(timeout=1000)
                        text = (text or "").strip()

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
        except Exception:
            pass
        finally:
            await browser.close()

    return items


async def fetch_blog_feeds() -> List[Dict[str, Any]]:
    tasks = [fetch_rss_feed(feed["url"], feed["source"], feed["type"], limit=5) for feed in BLOG_RSS_FEEDS]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    items = []
    for result in results:
        if isinstance(result, Exception):
            continue
        items.extend(result)
    return items


async def fetch_arxiv_feeds() -> List[Dict[str, Any]]:
    tasks = [fetch_rss_feed(feed["url"], feed["source"], feed["type"], limit=5) for feed in ARXIV_RSS_FEEDS]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    items = []
    for result in results:
        if isinstance(result, Exception):
            continue
        items.extend(result)
    return items


async def fetch_all_sources_async() -> List[Dict[str, Any]]:
    tasks = [
        fetch_blog_feeds(),
        fetch_arxiv_feeds(),
        fetch_github_trending(),
        fetch_huggingface_trending(),
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    items = []
    for result in results:
        if isinstance(result, Exception):
            print(f"Error fetching source: {result}")
            continue
        items.extend(result)
    return items

def fetch_all_sources() -> List[Dict[str, Any]]:
    return asyncio.run(fetch_all_sources_async())
