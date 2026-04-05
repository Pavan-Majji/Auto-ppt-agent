"""
Planner — uses LLM to create a structured slide plan from a user prompt.
Implements THOUGHT → ACTION → OBSERVATION pattern.
"""
from __future__ import annotations
import json, re, os
from core.llm import LLMClient
from core.logger import print_thought, print_action, print_observation, print_plan, get_logger
from agent.memory import AgentMemory
from agent.prompts import PLANNER_SYSTEM, planner_user, TEMPLATE_SELECTOR_SYSTEM

logger = get_logger("planner")


class Planner:
    def __init__(self, llm: LLMClient):
        self.llm = llm

    def plan(self, prompt: str, memory: AgentMemory) -> dict:
        """Generate a full slide plan. Returns plan dict."""

        # ── Step 1: Select template ───────────────────────────────────────────
        print_thought("Analysing the presentation topic and audience to pick the best visual template.")
        print_action("select_template", {"prompt": prompt[:80]})

        try:
            template = self.llm.complete(
                TEMPLATE_SELECTOR_SYSTEM,
                f"Topic: {prompt}"
            ).strip().lower().replace(" ", "_")
            # Validate
            from core.config import AVAILABLE_TEMPLATES, DEFAULT_TEMPLATE
            if template not in AVAILABLE_TEMPLATES:
                template = DEFAULT_TEMPLATE
        except Exception as e:
            logger.warning(f"Template selection failed: {e} — using default")
            template = "modern_minimal"

        print_observation(f"Template selected: {template}")
        memory.add_step(
            thought="Selecting visual template based on topic and audience",
            action="select_template",
            action_input={"prompt": prompt},
            observation=f"Template: {template}",
        )

        # ── Step 2: Generate plan ─────────────────────────────────────────────
        print_thought("Creating comprehensive slide structure with varied layouts and rich content plan.")
        print_action("generate_plan", {"model": self.llm.model, "prompt": prompt[:80]})

        # Get num_slides from environment if set
        num_slides_override = os.getenv("NUM_SLIDES")
        if num_slides_override:
            try:
                num_slides = int(num_slides_override)
                print_observation(f"Using custom slide count: {num_slides}")
            except ValueError:
                num_slides = None
        else:
            num_slides = None

        try:
            plan_prompt = planner_user(prompt)
            if num_slides:
                plan_prompt += f"\n\nIMPORTANT: Create exactly {num_slides} slides."
            plan = self.llm.complete_json(PLANNER_SYSTEM, plan_prompt)
        except Exception as e:
            logger.error(f"Plan generation failed: {e}")
            plan = self._fallback_plan(prompt, template)

        # Inject template if model didn't set it
        plan.setdefault("template", template)

        # ── Step 3: Validate & fix plan ───────────────────────────────────────
        print_thought("Validating slide plan structure and fixing any missing fields.")
        plan = self._validate_plan(plan, prompt)

        print_observation(
            f"Plan ready: {plan['num_slides']} slides, template={plan['template']}, "
            f"title='{plan['title']}'"
        )
        print_plan([f"[{s['type']}] {s['title']}" for s in plan["slides"]])

        memory.plan = plan
        memory.add_step(
            thought="Generating full slide plan",
            action="generate_plan",
            action_input={"prompt": prompt},
            observation=f"{plan['num_slides']} slides planned",
        )
        return plan

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _validate_plan(self, plan: dict, prompt: str) -> dict:
        slides = plan.get("slides", [])
        if not slides:
            return self._fallback_plan(prompt, plan.get("template", "modern_minimal"))

        # Ensure first slide is title type
        if slides[0].get("type", "") != "title":
            slides[0]["type"] = "title"

        # Ensure last slide is conclusion type
        if slides[-1].get("type", "") not in ("conclusion",):
            slides[-1]["type"] = "conclusion"

        # Fill missing fields
        for i, s in enumerate(slides, 1):
            s.setdefault("slide_number", i)
            s.setdefault("title", f"Slide {i}")
            s.setdefault("content", f"Content for {s['title']}")
            s.setdefault("type", "content")

        plan["slides"] = slides
        plan["num_slides"] = len(slides)
        plan.setdefault("title", prompt[:60])
        plan.setdefault("audience", "general")
        return plan

    def _fallback_plan(self, prompt: str, template: str) -> dict:
        """Minimal viable plan when LLM is unavailable."""
        topic = re.sub(r"(?i)(create|make|build|generate|design).*?(presentation|slides?|ppt|deck).*?(about|on|for)?", "", prompt).strip() or prompt
        return {
            "title": topic.title(),
            "template": template,
            "audience": "general",
            "num_slides": 7,
            "slides": [
                {"slide_number": 1, "type": "title",      "title": topic.title(), "subtitle": "A comprehensive overview", "presenter": ""},
                {"slide_number": 2, "type": "overview",   "title": "Agenda", "content": f"Introduction\nBackground\nKey Concepts\nApplications\nConclusion"},
                {"slide_number": 3, "type": "content",    "title": "Introduction", "content": f"What is {topic}?\nWhy it matters\nCurrent relevance\nScope of discussion"},
                {"slide_number": 4, "type": "content",    "title": "Background & Context", "content": f"Historical development of {topic}\nKey milestones\nEvolution over time"},
                {"slide_number": 5, "type": "two_column", "title": "Key Concepts", "left_title": "Core Ideas", "left_content": "Principle 1\nPrinciple 2\nPrinciple 3", "right_title": "Applications", "right_content": "Use case 1\nUse case 2\nUse case 3"},
                {"slide_number": 6, "type": "content",    "title": "Future Outlook", "content": f"Where {topic} is headed\nEmerging trends\nOpportunities ahead"},
                {"slide_number": 7, "type": "conclusion", "title": "Key Takeaways", "takeaways": [f"{topic} is important", "Multiple applications exist", "Future looks promising"], "cta": "Questions & Discussion"},
            ]
        }
