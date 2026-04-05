"""
PPT Agent — the main ReAct loop that orchestrates planning and execution.
Usage:
    agent = PPTAgent()
    result = agent.run("Create a 6-slide presentation on black holes for high school students")
"""
from __future__ import annotations
import os, re, time
from datetime import datetime
from pathlib import Path

from core.config import OUTPUT_DIR, MAX_REACT_STEPS
from core.llm import LLMClient
from core.logger import (print_section, print_thought, print_action,
                          print_observation, print_success, print_error, get_logger)
from agent.memory import AgentMemory
from agent.planner import Planner
from agent.executor import Executor

logger = get_logger("ppt_agent")


def _slugify(text: str) -> str:
    text = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[\s-]+", "_", text).strip("_")[:60]


class PPTAgent:
    """
    Autonomous agent that takes a prompt and builds a complete PPTX.

    ReAct Loop:
        1. THINK about the presentation requirements
        2. PLAN the slide structure (Planner)
        3. ENRICH each slide with content (Executor + LLM)
        4. BUILD the PPTX file (SlideBuilder)
        5. OBSERVE and report results
    """

    def __init__(self, enrich_content: bool = True, output_dir: str = OUTPUT_DIR):
        self.llm      = LLMClient()
        self.planner  = Planner(self.llm)
        self.executor = Executor(self.llm, enrich_content=enrich_content)
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        logger.info("PPT Agent initialised")

    # ── Public: run ───────────────────────────────────────────────────────────
    def run(self, prompt: str) -> dict:
        """
        Main entry point. Returns a result dict:
        {
          "success": True,
          "output_path": "...",
          "num_slides": 8,
          "template": "modern_minimal",
          "steps": 15,
          "duration_s": 12.3,
          "errors": [],
        }
        """
        start = time.time()
        memory = AgentMemory(prompt=prompt)

        print_section("🤖 AUTO-PPT AGENT — ReAct Loop Starting")
        print_thought(f"Received prompt: '{prompt}'")
        print_thought("I will: (1) plan the structure, (2) enrich content, (3) build the PPTX.")

        try:
            # ── Phase 1: Plan ─────────────────────────────────────────────────
            print_section("Phase 1 — PLANNING")
            plan = self.planner.plan(prompt, memory)

            # ── Phase 2: Execute ──────────────────────────────────────────────
            print_section("Phase 2 — BUILDING SLIDES")
            slug     = _slugify(plan.get("title", "presentation"))
            ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = os.path.join(self.output_dir, f"{slug}_{ts}.pptx")

            output = self.executor.execute(plan, memory, out_path)

            # ── Phase 3: Report ───────────────────────────────────────────────
            duration = round(time.time() - start, 1)
            print_section("Phase 3 — COMPLETE")
            print_success(f"Done in {duration}s — {plan['num_slides']} slides built")
            print_success(f"File: {output}")

            return {
                "success":     True,
                "output_path": output,
                "num_slides":  plan.get("num_slides", len(plan.get("slides", []))),
                "template":    plan.get("template", "unknown"),
                "title":       plan.get("title", ""),
                "steps":       len(memory.steps),
                "duration_s":  duration,
                "errors":      memory.errors,
            }

        except Exception as exc:
            duration = round(time.time() - start, 1)
            print_error(f"Agent failed after {duration}s: {exc}")
            return {
                "success":     False,
                "output_path": "",
                "error":       str(exc),
                "steps":       len(memory.steps),
                "duration_s":  duration,
                "errors":      memory.errors + [str(exc)],
            }
