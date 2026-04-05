"""
Executor — iterates the slide plan and builds the PPTX file.
Each slide goes through: THOUGHT → ENRICH → BUILD → OBSERVE.
"""
from __future__ import annotations
import os, random
from pathlib import Path
from core.llm import LLMClient
from core.logger import (print_thought, print_action, print_observation,
                          print_success, print_error, get_logger)
from agent.memory import AgentMemory
from agent.prompts import CONTENT_ENRICHER_SYSTEM, enricher_user
from presentation_engine.slide_builder import SlideBuilder
from presentation_engine.layout_manager import build_slide
from mcp_servers.image_server import generate_ai_image

logger = get_logger("executor")


class Executor:
    def __init__(self, llm: LLMClient, enrich_content: bool = True):
        self.llm     = llm
        self.enrich  = enrich_content

    def execute(self, plan: dict, memory: AgentMemory, output_path: str) -> str:
        """Build the PPTX from the plan dict. Returns output filepath."""

        template = plan.get("template", "modern_minimal")
        audience = plan.get("audience", "general")
        slides   = plan.get("slides", [])

        print_thought(f"Initialising SlideBuilder with template '{template}' for {len(slides)} slides.")
        builder = SlideBuilder(template_name=template)

        for slide_dict in slides:
            sn    = slide_dict.get("slide_number", 1)
            title = slide_dict.get("title", "Slide")
            stype = slide_dict.get("type", "content")

            print_thought(f"Building slide {sn}/{len(slides)}: [{stype}] '{title}'")

            # ── Content enrichment (skip for structural slides) ───────────────
            if self.enrich and stype in ("content", "two_column", "stats", "timeline", "overview", "conclusion"):
                print_action("enrich_content", {"slide": title})
                try:
                    # Provide specific instruction hint for the LLM based on slide type
                    type_hint = f"Make sure to include formatting suitable for a {stype} slide."
                    enriched = self.llm.complete(
                        CONTENT_ENRICHER_SYSTEM,
                        enricher_user(title, slide_dict.get("content", "") + " " + type_hint, audience),
                    )
                    # Force layout manager to use the newly enriched content string
                    slide_dict["content"] = enriched
                    for legacy_key in ["left_content", "right_content", "stats", "events", "takeaways"]:
                        slide_dict.pop(legacy_key, None)
                    
                    print_observation(f"Enriched: {len(enriched)} chars")
                    memory.add_step(
                        thought=f"Enriching content for slide: {title}",
                        action="enrich_content",
                        action_input={"slide_title": title},
                        observation=f"Enriched {len(enriched)} chars",
                    )
                    
                    # Generate AI image for visual slides
                    if stype in ("content", "two_column", "stats", "overview") and random.random() < 0.7:  # 70% chance
                        print_action("generate_image", {"slide": title})
                        try:
                            image_result = generate_ai_image(f"Professional illustration for: {title} - {slide_dict.get('content', '')[:100]}")
                            if image_result["status"] == "ok":
                                slide_dict["image"] = image_result
                                print_observation("AI image generated")
                            else:
                                print_observation("Image generation skipped")
                        except Exception as exc:
                            logger.warning(f"Image generation failed for '{title}': {exc}")
                except Exception as exc:
                    logger.warning(f"Enrichment failed for '{title}': {exc}")

            # ── Build slide ───────────────────────────────────────────────────
            print_action("build_slide", {"type": stype, "title": title, "slide_number": sn})
            try:
                build_slide(builder, slide_dict, slide_number=sn)
                print_observation(f"Slide {sn} built successfully")
                memory.add_step(
                    thought=f"Building {stype} slide",
                    action="build_slide",
                    action_input=slide_dict,
                    observation=f"Slide {sn} built",
                )
            except Exception as exc:
                err = f"Slide {sn} failed: {exc}"
                logger.error(err)
                memory.add_error(err)
                # Graceful fallback: build a plain content slide
                try:
                    builder.add_content_slide(
                        title=title,
                        content=slide_dict.get("content", "Content unavailable"),
                        slide_number=sn,
                    )
                    print_observation(f"Fallback slide {sn} built")
                except Exception as exc2:
                    logger.error(f"Fallback also failed: {exc2}")

        # ── Save ──────────────────────────────────────────────────────────────
        print_thought(f"All slides built. Saving presentation to '{output_path}'.")
        print_action("save_presentation", {"path": output_path})

        try:
            saved = builder.save(output_path)
            size  = Path(saved).stat().st_size // 1024
            memory.output_path = saved
            print_observation(f"Saved: {saved} ({size} KB)")
            print_success(f"Presentation saved → {saved}")
            memory.add_step(
                thought="Saving completed presentation",
                action="save_presentation",
                action_input={"path": output_path},
                observation=f"Saved {size} KB",
            )
            return saved
        except Exception as exc:
            err = f"Save failed: {exc}"
            print_error(err)
            memory.add_error(err)
            raise
