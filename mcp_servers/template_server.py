"""
MCP Server 4: Template Tools
Provides template management and recommendation.
"""
from __future__ import annotations
import json, sys, os
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.logger import get_logger

logger = get_logger("mcp_template")

TEMPLATE_FILE = Path(__file__).parent.parent / "design" / "templates" / "templates.json"


def _load() -> dict:
    return json.loads(TEMPLATE_FILE.read_text()) if TEMPLATE_FILE.exists() else {}


def get_template(name: str) -> dict:
    """MCP Tool: Get full template configuration."""
    templates = _load()
    if name not in templates:
        return {"status": "error", "message": f"Template '{name}' not found"}
    return {"status": "ok", "template": templates[name]}


def list_templates() -> dict:
    """MCP Tool: List all templates with descriptions."""
    templates = _load()
    return {"status": "ok", "templates": {k: {"name": v["name"], "description": v["description"]}
                                           for k, v in templates.items()}}


def recommend_template(topic: str, audience: str = "general") -> dict:
    """MCP Tool: Recommend a template based on topic and audience."""
    topic = topic.lower(); audience = audience.lower()
    # Rule-based recommendation
    if any(k in topic for k in ["tech","software","code","ai","data","cyber","hack","machine"]):
        return {"status": "ok", "template": "dark_tech",   "reason": "Tech topics suit the dark theme"}
    if any(k in topic for k in ["startup","pitch","business","investment","investor","revenue","market"]):
        return {"status": "ok", "template": "startup_pitch", "reason": "Business/pitch topics"}
    if any(k in topic for k in ["school","student","child","grade","class","learn","teach","education","kids"]):
        return {"status": "ok", "template": "education_visual", "reason": "Educational content for learners"}
    if any(k in topic for k in ["research","academic","study","paper","journal","science","university"]):
        return {"status": "ok", "template": "academic_clean", "reason": "Academic/research topics"}
    if any(k in topic for k in ["corporate","enterprise","company","annual","report","quarterly","professional"]):
        return {"status": "ok", "template": "corporate_professional", "reason": "Corporate presentations"}
    return {"status": "ok", "template": "modern_minimal", "reason": "Versatile default for general topics"}


MCP_TOOLS = [
    {"name": "get_template",       "description": "Get template config",
     "inputSchema": {"type":"object","properties":{"name":{"type":"string"}},"required":["name"]}},
    {"name": "list_templates",     "description": "List all templates",
     "inputSchema": {"type":"object","properties":{}}},
    {"name": "recommend_template", "description": "Recommend template for topic",
     "inputSchema": {"type":"object","properties":{"topic":{"type":"string"},"audience":{"type":"string"}},"required":["topic"]}},
]

TOOL_REGISTRY = {"get_template": get_template, "list_templates": list_templates, "recommend_template": recommend_template}


def handle_request(request: dict) -> dict:
    method = request.get("method",""); rid = request.get("id",1)
    if method == "initialize":
        return {"jsonrpc":"2.0","id":rid,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"auto-ppt-template-server","version":"1.0.0"}}}
    if method == "tools/list":
        return {"jsonrpc":"2.0","id":rid,"result":{"tools":MCP_TOOLS}}
    if method == "tools/call":
        params=request.get("params",{}); tool=params.get("name",""); args=params.get("arguments",{})
        fn=TOOL_REGISTRY.get(tool)
        if not fn: return {"jsonrpc":"2.0","id":rid,"error":{"code":-32601,"message":"Tool not found"}}
        try:
            result=fn(**args)
            return {"jsonrpc":"2.0","id":rid,"result":{"content":[{"type":"text","text":json.dumps(result)}]}}
        except Exception as e:
            return {"jsonrpc":"2.0","id":rid,"error":{"code":-32000,"message":str(e)}}
    return {"jsonrpc":"2.0","id":rid,"error":{"code":-32601,"message":"Method not found"}}


if __name__ == "__main__":
    logger.info("Template MCP Server running")
    for line in sys.stdin:
        line=line.strip()
        if not line: continue
        try:
            req=json.loads(line); resp=handle_request(req)
            print(json.dumps(resp), flush=True)
        except Exception as e:
            print(json.dumps({"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":str(e)}}), flush=True)
