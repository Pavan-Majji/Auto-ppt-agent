"""
MCP Server 1: PPT Tools
Exposes PPTX generation capabilities as MCP tools.
"""
from __future__ import annotations
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from presentation_engine.slide_builder import SlideBuilder
from core.logger import get_logger

logger = get_logger("mcp_ppt")

# ── Active presentations registry ─────────────────────────────────────────────
_sessions: dict[str, SlideBuilder] = {}


def create_presentation(session_id: str, template: str = "modern_minimal") -> dict:
    """MCP Tool: Initialise a new presentation session."""
    try:
        builder = SlideBuilder(template_name=template)
        _sessions[session_id] = builder
        return {"status": "ok", "session_id": session_id, "template": template}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def add_slide(session_id: str, slide_data: dict) -> dict:
    """MCP Tool: Add a slide to an existing session."""
    if session_id not in _sessions:
        return {"status": "error", "message": f"Session '{session_id}' not found"}
    from presentation_engine.layout_manager import build_slide
    try:
        build_slide(_sessions[session_id], slide_data,
                    slide_number=slide_data.get("slide_number", 1))
        return {"status": "ok", "slide": slide_data.get("title", "Untitled")}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def save_presentation(session_id: str, output_path: str) -> dict:
    """MCP Tool: Save and close a presentation session."""
    if session_id not in _sessions:
        return {"status": "error", "message": f"Session '{session_id}' not found"}
    try:
        path = _sessions[session_id].save(output_path)
        del _sessions[session_id]
        return {"status": "ok", "path": path}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def list_templates() -> dict:
    """MCP Tool: List all available design templates."""
    from core.config import AVAILABLE_TEMPLATES
    import json
    from pathlib import Path
    tpl_file = Path(__file__).parent.parent / "design" / "templates" / "templates.json"
    templates = json.loads(tpl_file.read_text()) if tpl_file.exists() else {}
    result = {}
    for k in AVAILABLE_TEMPLATES:
        t = templates.get(k, {})
        result[k] = {"name": t.get("name", k), "description": t.get("description", "")}
    return {"status": "ok", "templates": result}


# ── MCP Protocol Handler ──────────────────────────────────────────────────────
TOOL_REGISTRY = {
    "create_presentation": create_presentation,
    "add_slide":           add_slide,
    "save_presentation":   save_presentation,
    "list_templates":      list_templates,
}

MCP_TOOLS = [
    {
        "name": "create_presentation",
        "description": "Initialise a new presentation session",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "template":   {"type": "string", "enum": ["modern_minimal","startup_pitch","education_visual","dark_tech","corporate_professional","academic_clean"]}
            },
            "required": ["session_id"]
        }
    },
    {
        "name": "add_slide",
        "description": "Add a slide to an existing presentation",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "slide_data": {"type": "object"}
            },
            "required": ["session_id", "slide_data"]
        }
    },
    {
        "name": "save_presentation",
        "description": "Save the presentation to disk",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id":   {"type": "string"},
                "output_path":  {"type": "string"}
            },
            "required": ["session_id", "output_path"]
        }
    },
    {
        "name": "list_templates",
        "description": "List all available design templates",
        "inputSchema": {"type": "object", "properties": {}}
    },
]


def handle_request(request: dict) -> dict:
    method = request.get("method", "")
    rid    = request.get("id", 1)

    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "auto-ppt-ppt-server", "version": "1.0.0"}
        }}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": MCP_TOOLS}}

    if method == "tools/call":
        params   = request.get("params", {})
        tool     = params.get("name", "")
        args     = params.get("arguments", {})
        fn       = TOOL_REGISTRY.get(tool)
        if fn is None:
            return {"jsonrpc": "2.0", "id": rid,
                    "error": {"code": -32601, "message": f"Tool '{tool}' not found"}}
        try:
            result = fn(**args)
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"content": [{"type": "text", "text": json.dumps(result)}]}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid,
                    "error": {"code": -32000, "message": str(e)}}

    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    logger.info("PPT MCP Server running on stdio")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req  = json.loads(line)
            resp = handle_request(req)
            print(json.dumps(resp), flush=True)
        except Exception as e:
            print(json.dumps({"jsonrpc": "2.0", "id": None,
                              "error": {"code": -32700, "message": str(e)}}), flush=True)
