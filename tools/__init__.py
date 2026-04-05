"""
Tool wrappers — thin Python wrappers the agent calls directly.
These mirror the MCP server tools but are importable without a running server.
"""
from mcp_servers.ppt_server        import create_presentation, add_slide, save_presentation, list_templates
from mcp_servers.web_search_server import web_search, summarise_results
from mcp_servers.filesystem_server import list_files, file_info, ensure_directory, copy_file, delete_file
from mcp_servers.template_server   import get_template, recommend_template
from mcp_servers.image_server      import search_image, generate_placeholder

__all__ = [
    "create_presentation", "add_slide", "save_presentation", "list_templates",
    "web_search", "summarise_results",
    "list_files", "file_info", "ensure_directory", "copy_file", "delete_file",
    "get_template", "recommend_template",
    "search_image", "generate_placeholder",
]
