import requests
import logging

logger = logging.getLogger(__name__)

GITHUB_API = "https://api.github.com/search/repositories"
HEADERS = {"Accept": "application/vnd.github.v3+json"}


def search_repos(keyword: str, top_n: int = 3) -> dict:
    """
    Search GitHub for top repositories matching a keyword.

    Args:
        keyword: Search term (e.g., "machine learning").
        top_n:   Number of top repos to return (default 3).

    Returns:
        Dict with "query" key and "top_repos" list.

    Raises:
        RuntimeError: On API failure.
        ValueError:   If no repositories found.
    """
    params = {
        "q": keyword,
        "sort": "stars",
        "order": "desc",
        "per_page": top_n,
    }

    try:
        response = requests.get(GITHUB_API, headers=HEADERS, params=params, timeout=8)

        if response.status_code == 403:
            raise RuntimeError("GitHub API rate limit exceeded. Try again in a few minutes.")
        if response.status_code != 200:
            raise RuntimeError(f"GitHub API error {response.status_code}")

        data = response.json()
        items = data.get("items", [])

        if not items:
            raise ValueError(f"No GitHub repositories found for: '{keyword}'")

        repos = []
        for repo in items[:top_n]:
            repos.append({
                "name":        repo["full_name"],
                "description": repo.get("description") or "No description provided.",
                "stars":       f"{repo['stargazers_count']:,}",
                "language":    repo.get("language") or "N/A",
                "url":         repo["html_url"],
                "forks":       f"{repo.get('forks_count', 0):,}",
            })

        return {
            "query":     keyword,
            "top_repos": repos,
        }

    except requests.Timeout:
        raise RuntimeError(f"GitHub API timed out for query: {keyword}")
    except requests.RequestException as e:
        raise RuntimeError(f"GitHub API request failed: {e}")
