from typing import List, Dict, Any
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import datetime

def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def fetch_github_trending(limit: int = 10) -> List[Dict[str, Any]]:
    url = "https://github.com/trending"
    items: List[Dict[str, Any]] = []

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
        
        try:
            page.goto(url, wait_until="networkidle", timeout=15000)
            page.wait_for_selector("article.Box-row", timeout=7000)
            
            html = page.content()
            soup = BeautifulSoup(html, "html.parser")
            
            for article in soup.select("article.Box-row")[:limit]:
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
        except Exception as e:
            print("Error:", e)
        finally:
            browser.close()

    return items

print(fetch_github_trending())
