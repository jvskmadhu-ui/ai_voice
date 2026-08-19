"""Read-only Wikipedia lookups for factual assistant questions."""
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen


WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "AvaVoiceAssistant/1.0 (local learning project)"


def _request(params: dict) -> dict:
    url = WIKIPEDIA_API + "?" + urlencode(params)
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def lookup(question: str) -> dict | None:
    """Return the best matching Wikipedia lead summary, or None when unavailable."""
    try:
        search = _request({"action": "query", "list": "search", "srsearch": question, "srlimit": 1, "format": "json"})
        results = search.get("query", {}).get("search", [])
        if not results:
            return None
        title = results[0]["title"]
        page = _request({"action": "query", "prop": "extracts|info", "inprop": "url", "exintro": 1, "explaintext": 1, "redirects": 1, "titles": title, "format": "json"})
        pages = page.get("query", {}).get("pages", {})
        item = next(iter(pages.values()), {})
        extract = " ".join(item.get("extract", "").split())
        if not extract:
            return None
        if len(extract) > 700:
            extract = extract[:697].rsplit(" ", 1)[0] + "..."
        return {"title": item.get("title", title), "summary": extract, "url": item.get("fullurl", "https://en.wikipedia.org/wiki/" + title.replace(" ", "_"))}
    except (OSError, ValueError, KeyError):
        return None
