import os
import requests
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# GNews free tier: 100 requests/day, no credit card required
# Sign up at https://gnews.io to get a free API key
GNEWS_API_KEY = os.getenv("GNEWS_API_KEY", "")
GNEWS_URL = "https://gnews.io/api/v4/search"

# Fallback: NewsAPI (also free tier)
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")
NEWSAPI_URL = "https://newsapi.org/v2/everything"


def get_news(topic: str, max_articles: int = 3) -> dict:
    """
    Fetch top news articles for a topic.
    Tries GNews first, then NewsAPI, then RSS fallback.

    Args:
        topic:        Topic to search news for (e.g., "artificial intelligence").
        max_articles: Number of articles to return.

    Returns:
        Dict with "topic" key and "articles" list.
    """
    if GNEWS_API_KEY:
        return _gnews(topic, max_articles)
    elif NEWSAPI_KEY:
        return _newsapi(topic, max_articles)
    else:
        return _rss_fallback(topic, max_articles)


def _gnews(topic: str, n: int) -> dict:
    """Fetch from GNews API."""
    params = {
        "q": topic,
        "token": GNEWS_API_KEY,
        "lang": "en",
        "max": n,
        "sortby": "publishedAt",
    }
    resp = requests.get(GNEWS_URL, params=params, timeout=8)
    resp.raise_for_status()
    articles = resp.json().get("articles", [])
    return {"topic": topic, "articles": _fmt_articles(articles, "gnews")}


def _newsapi(topic: str, n: int) -> dict:
    """Fetch from NewsAPI."""
    params = {
        "q": topic,
        "apiKey": NEWSAPI_KEY,
        "language": "en",
        "pageSize": n,
        "sortBy": "publishedAt",
    }
    resp = requests.get(NEWSAPI_URL, params=params, timeout=8)
    resp.raise_for_status()
    articles = resp.json().get("articles", [])
    return {"topic": topic, "articles": _fmt_articles(articles, "newsapi")}


def _rss_fallback(topic: str, n: int) -> dict:
    """
    Free fallback: use BBC RSS via rss2json.com (no key needed for low usage).
    Returns a note about missing API keys.
    """
    try:
        resp = requests.get(
            "https://api.rss2json.com/v1/api.json",
            params={"rss_url": "https://feeds.bbci.co.uk/news/rss.xml"},
            timeout=8,
        )
        resp.raise_for_status()
        items = resp.json().get("items", [])[:n]
        articles = [{"title": i["title"], "source": "BBC News", "url": i["link"]} for i in items]
        return {
            "topic": topic,
            "articles": articles,
            "note": "No news API key configured (GNEWS_API_KEY or NEWSAPI_KEY). Showing general BBC headlines.",
        }
    except Exception:
        return {
            "topic": topic,
            "articles": [],
            "note": "News tool requires GNEWS_API_KEY or NEWSAPI_KEY in .env to function.",
        }


def _fmt_articles(raw: list, source_type: str) -> list:
    """Normalize article format across providers."""
    out = []
    for a in raw:
        out.append({
            "title":       a.get("title", "No title"),
            "source":      a.get("source", {}).get("name", "Unknown") if source_type == "newsapi"
                           else a.get("source", {}).get("name", "Unknown"),
            "published":   a.get("publishedAt", ""),
            "url":         a.get("url", ""),
            "description": (a.get("description") or "")[:200],
        })
    return out
