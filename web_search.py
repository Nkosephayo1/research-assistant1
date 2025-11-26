# web_search.py
import requests
from bs4 import BeautifulSoup


def search_web(query: str, num_results: int = 5):
    """
    Search the web using DuckDuckGo (free alternative) and return a list of dictionaries
    containing title, URL, and snippet.
    """
    query = query.replace(" ", "+")
    url = f"https://duckduckgo.com/html/?q={query}"
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    results = []

    for result in soup.find_all("a", {"class": "result__a"}, limit=num_results):
        href = result.get("href")
        title = result.get_text()
        snippet_tag = result.find_parent("div", {"class": "result"})
        snippet = ""
        if snippet_tag:
            snippet_elem = snippet_tag.find("a", {"class": "result__snippet"})
            if snippet_elem:
                snippet = snippet_elem.get_text()
        results.append({"title": title, "url": href, "snippet": snippet})
    return results
