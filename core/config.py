"""
Configuration for Auto-PPT Agent
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if present
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / '.env')

# ── API Keys ──────────────────────────────────────────────────────────────────
# ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
# OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY", "")

# ── Model Settings ────────────────────────────────────────────────────────────
# LLM_PROVIDER  = os.getenv("LLM_PROVIDER", "anthropic")   # "anthropic" | "openai"
# LLM_MODEL     = os.getenv("LLM_MODEL", "claude-sonnet-4-20250514")
LLM_PROVIDER  = os.getenv("LLM_PROVIDER", "huggingface")   # "huggingface" | "ollama"
LLM_MODEL     = os.getenv("LLM_MODEL", "meta-llama/Meta-Llama-3-8B-Instruct")
MAX_TOKENS    = int(os.getenv("MAX_TOKENS", "4096"))
TEMPERATURE   = float(os.getenv("TEMPERATURE", "0.3"))

# ── Agent Settings ────────────────────────────────────────────────────────────
MAX_REACT_STEPS   = int(os.getenv("MAX_REACT_STEPS", "30"))
MAX_SLIDES        = int(os.getenv("MAX_SLIDES", "15"))
MIN_SLIDES        = int(os.getenv("MIN_SLIDES", "3"))
DEFAULT_TEMPLATE  = os.getenv("DEFAULT_TEMPLATE", "modern_minimal")

# ── Output Settings ───────────────────────────────────────────────────────────
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output/generated_ppt")

# ── Design Defaults ───────────────────────────────────────────────────────────
SLIDE_WIDTH_INCHES  = 13.333
SLIDE_HEIGHT_INCHES = 7.5

# ── Available Templates ───────────────────────────────────────────────────────
AVAILABLE_TEMPLATES = [
    "modern_minimal",
    "startup_pitch",
    "education_visual",
    "dark_tech",
    "corporate_professional",
    "academic_clean",
]

# ── MCP Server Ports ──────────────────────────────────────────────────────────
MCP_PPT_PORT        = 8001
MCP_SEARCH_PORT     = 8002
MCP_FILESYSTEM_PORT = 8003
MCP_TEMPLATE_PORT   = 8004
MCP_IMAGE_PORT      = 8005
