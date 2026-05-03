import requests
import logging

logger = logging.getLogger(__name__)

WIKI_API = "https://en.wikipedia.org/api/rest_v1/page/summary"


def search_wikipedia(topic: str) -> dict:
    """
    Fetch a Wikipedia summary for a given topic.
    Uses Wikipedia's free REST API — no API key required.

    Args:
        topic: Topic to look up (e.g., "transformer architecture").

    Returns:
        Dict with title, summary, url, and thumbnail info.

    Raises:
        ValueError:  If the topic is not found on Wikipedia.
        RuntimeError: On network failure.
    """
    # Normalize topic for URL (replace spaces with underscores)
    topic_slug = topic.strip().replace(" ", "_")

    try:
        response = requests.get(
            f"{WIKI_API}/{topic_slug}",
            headers={"User-Agent": "AI-Ops-Assistant/2.0"},
            timeout=8,
        )

        if response.status_code == 404:
            # Try a search to find the best match
            return _search_fallback(topic)

        if response.status_code != 200:
            raise RuntimeError(f"Wikipedia API error: {response.status_code}")

        data = response.json()

        if data.get("type") == "disambiguation":
            # Disambiguation page — try the search fallback
            return _search_fallback(topic)

        return {
            "title":      data.get("title", topic),
            "summary":    data.get("extract", "No summary available.")[:600],  # cap length
            "url":        data.get("content_urls", {}).get("desktop", {}).get("page", ""),
            "categories": data.get("description", ""),
        }

    except requests.Timeout:
        raise RuntimeError(f"Wikipedia timed out for: {topic}")
    except requests.RequestException as e:
        raise RuntimeError(f"Wikipedia request failed: {e}")


def _search_fallback(topic: str) -> dict:
    """Use Wikipedia's opensearch to find the best page for a loose topic."""
    try:
        resp = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "opensearch",
                "search": topic,
                "limit": 1,
                "format": "json",
            },
            headers={"User-Agent": "AI-Ops-Assistant/2.0"},
            timeout=8,
        )
        data = resp.json()
        titles = data[1]
        if not titles:
            raise ValueError(f"No Wikipedia article found for: '{topic}'")

        # Recursively fetch the best match
        return search_wikipedia(titles[0])

    except Exception as e:
        raise ValueError(f"Wikipedia search failed for '{topic}': {e}")
