"""
Agent Memory — tracks thoughts, actions, observations and the slide plan.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Step:
    thought:     str
    action:      str
    action_input: Any
    observation: str = ""
    success:     bool = True


@dataclass
class AgentMemory:
    prompt:      str = ""
    plan:        dict = field(default_factory=dict)
    steps:       list[Step] = field(default_factory=list)
    slide_data:  list[dict] = field(default_factory=list)
    search_cache: dict = field(default_factory=dict)
    output_path: str = ""
    errors:      list[str] = field(default_factory=list)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def add_step(self, thought: str, action: str, action_input: Any,
                 observation: str = "", success: bool = True) -> Step:
        step = Step(thought=thought, action=action,
                    action_input=action_input,
                    observation=observation, success=success)
        self.steps.append(step)
        return step

    def add_error(self, msg: str):
        self.errors.append(msg)

    def log_search(self, query: str, result: str):
        self.search_cache[query] = result

    def get_search(self, query: str) -> str | None:
        return self.search_cache.get(query)

    def summary(self) -> str:
        lines = [
            f"Prompt: {self.prompt}",
            f"Steps:  {len(self.steps)}",
            f"Slides: {len(self.slide_data)}",
            f"Errors: {len(self.errors)}",
            f"Output: {self.output_path}",
        ]
        return "\n".join(lines)
