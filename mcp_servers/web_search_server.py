"""
MCP Server 2: Web Search Tools
Provides web search capabilities for content enrichment.
Falls back to LLM knowledge when no search API is available.
"""
from __future__ import annotations
import json, sys, os, re, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.logger import get_logger

logger = get_logger("mcp_search")

SERPER_API_KEY  = os.getenv("SERPER_API_KEY", "")
BRAVE_API_KEY   = os.getenv("BRAVE_API_KEY", "")


def web_search(query: str, num_results: int = 5) -> dict:
    """
    MCP Tool: Search the web for a query.
    Tries Serper → Brave → DuckDuckGo → fallback.
    """
    query = query.strip()
    if not query:
        return {"status": "error", "message": "Empty query"}

    # Try Serper
    if SERPER_API_KEY:
        result = _serper_search(query, num_results)
        if result["status"] == "ok":
            return result

    # Try Brave
    if BRAVE_API_KEY:
        result = _brave_search(query, num_results)
        if result["status"] == "ok":
            return result

    # Try DuckDuckGo (no key needed)
    result = _ddg_search(query, num_results)
    if result["status"] == "ok":
        return result

    # LLM fallback
    return _llm_fallback(query)


def _serper_search(query: str, n: int) -> dict:
    try:
        data = json.dumps({"q": query, "num": n}).encode()
        req  = urllib.request.Request(
            "https://google.serper.dev/search",
            data=data,
            headers={"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            resp = json.loads(r.read())
        results = [{"title": i.get("title",""), "snippet": i.get("snippet",""), "url": i.get("link","")}
                   for i in resp.get("organic", [])[:n]]
        return {"status": "ok", "source": "serper", "query": query, "results": results}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def _brave_search(query: str, n: int) -> dict:
    try:
        url  = f"https://api.search.brave.com/res/v1/web/search?q={urllib.parse.quote(query)}&count={n}"
        req  = urllib.request.Request(url, headers={"Accept": "application/json",
                                                     "X-Subscription-Token": BRAVE_API_KEY})
        with urllib.request.urlopen(req, timeout=5) as r:
            resp = json.loads(r.read())
        results = [{"title": i.get("title",""), "snippet": i.get("description",""), "url": i.get("url","")}
                   for i in resp.get("web", {}).get("results", [])[:n]]
        return {"status": "ok", "source": "brave", "query": query, "results": results}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def _ddg_search(query: str, n: int) -> dict:
    try:
        url  = f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_redirect=1"
        req  = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            resp = json.loads(r.read())
        results = []
        for item in resp.get("RelatedTopics", [])[:n]:
            if isinstance(item, dict) and "Text" in item:
                results.append({"title": item.get("Text","")[:60], "snippet": item.get("Text",""), "url": item.get("FirstURL","")})
        if results:
            return {"status": "ok", "source": "duckduckgo", "query": query, "results": results}
        return {"status": "error", "message": "No results"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def _llm_fallback(query: str) -> dict:
    """Return a note that search is unavailable."""
    return {
        "status": "ok",
        "source": "llm_knowledge",
        "query": query,
        "results": [{"title": "LLM Knowledge", "snippet": f"Using LLM knowledge base for: {query}", "url": ""}],
        "note": "No search API available — content will be generated from LLM knowledge."
    }


def summarise_results(results: list[dict], max_chars: int = 800) -> str:
    """Condense search results into a paragraph."""
    parts = []
    for r in results:
        snippet = r.get("snippet", "").strip()
        if snippet:
            parts.append(snippet)
    text = " ".join(parts)
    return text[:max_chars] if len(text) > max_chars else text


# ── MCP Tools ─────────────────────────────────────────────────────────────────
MCP_TOOLS = [
    {
        "name": "web_search",
        "description": "Search the web for information on a topic",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query":       {"type": "string", "description": "Search query"},
                "num_results": {"type": "integer", "description": "Number of results (1-10)", "default": 5}
            },
            "required": ["query"]
        }
    }
]

TOOL_REGISTRY = {"web_search": web_search}


def handle_request(request: dict) -> dict:
    method = request.get("method", "")
    rid    = request.get("id", 1)

    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "auto-ppt-search-server", "version": "1.0.0"}
        }}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        params = request.get("params", {})
        tool   = params.get("name", "")
        args   = params.get("arguments", {})
        fn     = TOOL_REGISTRY.get(tool)
        if fn is None:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Tool not found"}}
        try:
            result = fn(**args)
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"content": [{"type": "text", "text": json.dumps(result)}]}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32000, "message": str(e)}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    logger.info("Search MCP Server running")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req  = json.loads(line)
            resp = handle_request(req)
            print(json.dumps(resp), flush=True)
        except Exception as e:
            print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}), flush=True)
