import requests
from bs4 import BeautifulSoup


import requests
from bs4 import BeautifulSoup

def search(query):
    url = f"https://html.duckduckgo.com/html/?q={query}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    res = requests.get(url, headers=headers)
    soup = BeautifulSoup(res.text, "html.parser")

    results = []
    # DuckDuckGo HTML results are usually in .result or .web-result
    for res in soup.select(".result") or soup.select(".web-result"):
        link_tag = res.select_one(".result__a") or res.select_one("a")
        snippet_tag = res.select_one(".result__snippet") or res.select_one(".snippet")
        
        if link_tag and link_tag.get("href"):
            results.append({
                "title": link_tag.get_text(strip=True),
                "link": link_tag.get("href"),
                "snippet": snippet_tag.get_text(strip=True) if snippet_tag else ""
            })

    return results