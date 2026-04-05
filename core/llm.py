"""
LLM Client

Supports multiple providers with automatic fallback:

Priority order:
1. HuggingFace (Recommended - Free with token)
2. Ollama (Local inference - No API key needed)
3. Rule-based fallback (No internet required)

SETUP INSTRUCTIONS:

1. HuggingFace (Recommended):
   - Get free token from https://huggingface.co/settings/tokens
   - Set HF_TOKEN environment variable
   - Models available: meta-llama/Meta-Llama-3-8B-Instruct, mistral, etc.

2. Ollama (Local):
   - Download from https://ollama.ai
   - Run: ollama run qwen2.5
   - Set OLLAMA_MODEL and OLLAMA_URL env vars

3. Other Providers (Optional - uncomment code below):
   - Anthropic Claude: Set ANTHROPIC_API_KEY
   - OpenAI: Set OPENAI_API_KEY
   - Google Gemini: Set GOOGLE_API_KEY

Designed for agent systems.
"""

from __future__ import annotations
import json
import re
import os
import requests
from typing import Any, Optional
from core.logger import get_logger
from core.config import MAX_TOKENS, TEMPERATURE

logger = get_logger("llm")


HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = os.getenv("HF_MODEL", "meta-llama/Meta-Llama-3-8B-Instruct")

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")

REQUEST_TIMEOUT = 60
MAX_RETRIES = 2

# ── Alternative providers (uncomment to use) ──────────────────────────────────
# ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


class LLMClient:

    def __init__(self):

        self.hf_available = HF_TOKEN is not None
        self.ollama_available = self._check_ollama()

        # Set model property for compatibility
        if self.hf_available:
            self.model = HF_MODEL
        elif self.ollama_available:
            self.model = OLLAMA_MODEL
        else:
            self.model = "fallback"

        logger.info(
            f"LLM Providers — HF:{self.hf_available} | Ollama:{self.ollama_available} | Model: {self.model}"
        )

    # --------------------------------------------------------
    # Provider availability
    # --------------------------------------------------------

    def _check_ollama(self) -> bool:
        try:
            r = requests.get("http://localhost:11434/api/tags", timeout=2)
            return r.status_code == 200
        except Exception:
            return False

    # --------------------------------------------------------
    # Public completion interface
    # --------------------------------------------------------

    def complete(self, system: str, user: str) -> str:

        prompt = f"{system}\n\n{user}"

        # 1. HuggingFace
        if self.hf_available:
            try:
                return self._hf_generate(prompt)
            except Exception as e:
                logger.warning(f"HuggingFace failed: {e}")

        # 2. Ollama fallback
        if self.ollama_available:
            try:
                return self._ollama_generate(prompt)
            except Exception as e:
                logger.warning(f"Ollama failed: {e}")

        # 3. rule fallback
        logger.warning("All providers failed — using rule fallback")

        return self._fallback(user)

    # --------------------------------------------------------
    # HuggingFace provider
    # --------------------------------------------------------
    def _hf_generate(self, prompt: str) -> str:

        url = "https://router.huggingface.co/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {HF_TOKEN}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": HF_MODEL,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": MAX_TOKENS,
            "temperature": TEMPERATURE
        }

        for _ in range(MAX_RETRIES):

            r = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=REQUEST_TIMEOUT
            )

            if r.status_code == 200:
                data = r.json()
                return data["choices"][0]["message"]["content"]

        raise RuntimeError("HF generation failed")

    # --------------------------------------------------------
    # Ollama provider
    # --------------------------------------------------------

    def _ollama_generate(self, prompt: str) -> str:

        payload = {
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": TEMPERATURE,
                "num_predict": MAX_TOKENS
            }
        }

        for _ in range(MAX_RETRIES):

            r = requests.post(
                OLLAMA_URL,
                json=payload,
                timeout=REQUEST_TIMEOUT
            )

            if r.status_code == 200:
                data = r.json()
                return data["response"]

        raise RuntimeError("Ollama generation failed")

    # --------------------------------------------------------
    # Rule fallback
    # --------------------------------------------------------

    def _fallback(self, prompt: str) -> str:

        topic = re.sub(
            r"(?i)(create|make|generate).*?(ppt|slides?|presentation).*?(about|on)?",
            "",
            prompt
        ).strip()

        topic = topic or "Unknown Topic"

        plan = {
            "title": topic.title(),
            "template": "modern_minimal",
            "num_slides": 6,
            "slides": [
                {
                    "slide_number": 1,
                    "type": "title",
                    "title": topic.title(),
                    "content": "An overview"
                },
                {
                    "slide_number": 2,
                    "type": "overview",
                    "title": "Overview",
                    "content": f"Introduction to {topic}"
                },
                {
                    "slide_number": 3,
                    "type": "content",
                    "title": "Background",
                    "content": f"History of {topic}"
                },
                {
                    "slide_number": 4,
                    "type": "content",
                    "title": "Key Concepts",
                    "content": f"Important ideas of {topic}"
                },
                {
                    "slide_number": 5,
                    "type": "content",
                    "title": "Applications",
                    "content": f"Real world use of {topic}"
                },
                {
                    "slide_number": 6,
                    "type": "conclusion",
                    "title": "Conclusion",
                    "content": f"Summary of {topic}"
                }
            ]
        }

        return json.dumps(plan)

    # --------------------------------------------------------
    # JSON helper
    # --------------------------------------------------------

    def complete_json(self, system: str, user: str) -> Any:

        raw = self.complete(system, user)

        raw = re.sub(r"```(?:json)?", "", raw).strip().strip("`")

        try:
            return json.loads(raw)

        except json.JSONDecodeError:

            m = re.search(r"(\{.*\}|\[.*\])", raw, re.DOTALL)

            if m:
                return json.loads(m.group(1))

            raise ValueError(
                f"Could not parse JSON from LLM response:\n{raw[:500]}"
            )