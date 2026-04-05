"""
MCP Server 5: Image Tools
Handles image search and AI-generated images for slides.
"""
from __future__ import annotations
import json, sys, os, urllib.request, urllib.parse, base64, io
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.logger import get_logger

# Load environment variables
from dotenv import load_dotenv
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / '.env')

logger = get_logger("mcp_image")

UNSPLASH_KEY = os.getenv("UNSPLASH_ACCESS_KEY", "")
PEXELS_KEY   = os.getenv("PEXELS_API_KEY", "")
HF_TOKEN = os.getenv("HF_TOKEN", "")


def search_image(query: str, orientation: str = "landscape") -> dict:
    """MCP Tool: Search for a relevant image URL."""
    if UNSPLASH_KEY:
        result = _unsplash(query, orientation)
        if result["status"] == "ok":
            return result
    if PEXELS_KEY:
        result = _pexels(query, orientation)
        if result["status"] == "ok":
            return result
    # Return a placeholder URL (will be skipped gracefully)
    return {
        "status": "ok",
        "source": "placeholder",
        "url": "",
        "alt": query,
        "note": "No image API configured — slide will use design elements instead"
    }


def _unsplash(query: str, orientation: str) -> dict:
    try:
        url = (f"https://api.unsplash.com/search/photos"
               f"?query={urllib.parse.quote(query)}&orientation={orientation}&per_page=1")
        req = urllib.request.Request(url, headers={"Authorization": f"Client-ID {UNSPLASH_KEY}"})
        with urllib.request.urlopen(req, timeout=5) as r:
            data = json.loads(r.read())
        results = data.get("results", [])
        if results:
            img = results[0]
            return {"status": "ok", "source": "unsplash",
                    "url": img["urls"]["regular"], "alt": img.get("alt_description", query)}
        return {"status": "error", "message": "No results"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def _pexels(query: str, orientation: str) -> dict:
    try:
        url = f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&per_page=1"
        req = urllib.request.Request(url, headers={"Authorization": PEXELS_KEY})
        with urllib.request.urlopen(req, timeout=5) as r:
            data = json.loads(r.read())
        photos = data.get("photos", [])
        if photos:
            return {"status": "ok", "source": "pexels",
                    "url": photos[0]["src"]["large"], "alt": query}
        return {"status": "error", "message": "No results"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def generate_ai_image(prompt: str, width: int = 512, height: int = 512) -> dict:
    """MCP Tool: Generate an AI image using Pollinations (free, keyless)."""
    try:
        # Use pollinations.ai for ultra-reliable free image generation instead of deprecated HF tier
        # Enhance prompt automatically for maximum visual quality on slides
        enhanced_prompt = f"{prompt}, professional photography, high quality, highly detailed, 8k resolution, minimalist corporate presentation style"
        encoded_prompt = urllib.parse.quote(enhanced_prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true&model=flux"
        
        req = urllib.request.Request(url, headers={"User-Agent": "Auto-PPT-Agent"})
        with urllib.request.urlopen(req, timeout=30) as r:
            if r.headers.get("content-type", "").startswith("image/"):
                image_data = r.read()
                b64_image = base64.b64encode(image_data).decode()
                return {
                    "status": "ok",
                    "source": "pollinations_ai",
                    "data": f"data:image/jpeg;base64,{b64_image}",
                    "alt": prompt,
                    "width": width,
                    "height": height
                }
            else:
                return {"status": "error", "message": "Unexpected response format"}
    except Exception as e:
        logger.error(f"AI image generation failed: {e}")
        return {"status": "error", "message": str(e)}


def generate_placeholder(width: int = 800, height: int = 400, text: str = "") -> dict:
    """MCP Tool: Generate a placeholder image description."""
    return {
        "status": "ok",
        "type": "placeholder",
        "width": width,
        "height": height,
        "text": text,
        "note": "No image API configured. Using placeholder design instead."
    }


MCP_TOOLS = [
    {"name": "search_image",       "description": "Search for an image by topic",
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string"}, "orientation": {"type": "string", "enum": ["landscape","portrait","squarish"]}},
         "required": ["query"]}},
    {"name": "generate_ai_image",  "description": "Generate an AI image from text prompt",
     "inputSchema": {"type": "object", "properties": {
         "prompt": {"type": "string"}, "width": {"type": "integer", "default": 512}, "height": {"type": "integer", "default": 512}},
         "required": ["prompt"]}},
    {"name": "generate_placeholder","description": "Generate placeholder image info",
     "inputSchema": {"type": "object", "properties": {
         "width": {"type": "integer"}, "height": {"type": "integer"}, "text": {"type": "string"}}}},
]

TOOL_REGISTRY = {
    "search_image": search_image, 
    "generate_ai_image": generate_ai_image,
    "generate_placeholder": generate_placeholder
}


def handle_request(request: dict) -> dict:
    method = request.get("method", ""); rid = request.get("id", 1)
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
            "serverInfo": {"name": "auto-ppt-image-server", "version": "1.0.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        params = request.get("params", {}); tool = params.get("name", ""); args = params.get("arguments", {})
        fn = TOOL_REGISTRY.get(tool)
        if not fn:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Tool not found"}}
        try:
            result = fn(**args)
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"content": [{"type": "text", "text": json.dumps(result)}]}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32000, "message": str(e)}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    logger.info("Image MCP Server running")
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try:
            req = json.loads(line); resp = handle_request(req)
            print(json.dumps(resp), flush=True)
        except Exception as e:
            print(json.dumps({"jsonrpc": "2.0", "id": None,
                              "error": {"code": -32700, "message": str(e)}}), flush=True)
