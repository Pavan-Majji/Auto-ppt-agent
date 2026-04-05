"""
MCP Server 3: Filesystem Tools
Handles file operations for the agent.
"""
from __future__ import annotations
import json, sys, os, shutil
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.logger import get_logger

logger = get_logger("mcp_filesystem")


def list_files(directory: str = "output/generated_ppt") -> dict:
    """MCP Tool: List files in a directory."""
    try:
        p = Path(directory)
        if not p.exists():
            return {"status": "ok", "files": [], "count": 0}
        files = [{"name": f.name, "size_kb": f.stat().st_size // 1024,
                  "path": str(f)} for f in sorted(p.iterdir()) if f.is_file()]
        return {"status": "ok", "files": files, "count": len(files)}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def file_info(path: str) -> dict:
    """MCP Tool: Get metadata for a file."""
    try:
        p = Path(path)
        if not p.exists():
            return {"status": "error", "message": f"File not found: {path}"}
        return {"status": "ok", "name": p.name, "size_kb": p.stat().st_size // 1024,
                "exists": True, "path": str(p.resolve())}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def delete_file(path: str) -> dict:
    """MCP Tool: Delete a file."""
    try:
        Path(path).unlink()
        return {"status": "ok", "deleted": path}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def copy_file(src: str, dst: str) -> dict:
    """MCP Tool: Copy a file."""
    try:
        Path(dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return {"status": "ok", "src": src, "dst": dst}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def ensure_directory(path: str) -> dict:
    """MCP Tool: Create directory if it doesn't exist."""
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return {"status": "ok", "path": path}
    except Exception as e:
        return {"status": "error", "message": str(e)}


MCP_TOOLS = [
    {"name": "list_files",    "description": "List files in a directory",
     "inputSchema": {"type": "object", "properties": {"directory": {"type": "string"}}}},
    {"name": "file_info",     "description": "Get file metadata",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "delete_file",   "description": "Delete a file",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "copy_file",     "description": "Copy a file",
     "inputSchema": {"type": "object", "properties": {"src": {"type": "string"}, "dst": {"type": "string"}}, "required": ["src","dst"]}},
    {"name": "ensure_directory","description": "Create directory",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
]

TOOL_REGISTRY = {
    "list_files": list_files, "file_info": file_info,
    "delete_file": delete_file, "copy_file": copy_file,
    "ensure_directory": ensure_directory,
}


def handle_request(request: dict) -> dict:
    method = request.get("method", ""); rid = request.get("id", 1)
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
            "serverInfo": {"name": "auto-ppt-filesystem-server", "version": "1.0.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        params = request.get("params", {}); tool = params.get("name",""); args = params.get("arguments",{})
        fn = TOOL_REGISTRY.get(tool)
        if fn is None:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Tool not found"}}
        try:
            result = fn(**args)
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(result)}]}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32000, "message": str(e)}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    logger.info("Filesystem MCP Server running")
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try:
            req = json.loads(line); resp = handle_request(req)
            print(json.dumps(resp), flush=True)
        except Exception as e:
            print(json.dumps({"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":str(e)}}), flush=True)
