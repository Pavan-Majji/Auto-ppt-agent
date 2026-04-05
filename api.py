"""
Core API for Auto-PPT Agent
Provides unified interface for all frontends (Streamlit, CLI, API, React)
"""
from __future__ import annotations
import os
from typing import Optional
from agent.ppt_agent import PPTAgent
from core.logger import get_logger

logger = get_logger("api")


def generate_presentation(
    prompt: str,
    num_slides: int = 7,
    template: Optional[str] = None,
    enrich_content: bool = True,
    output_dir: str = "output/generated_ppt"
) -> dict:
    """
    Main API function to generate a presentation.
    
    Args:
        prompt: The presentation topic/prompt
        num_slides: Number of slides to generate
        template: Optional template override
        enrich_content: Whether to enrich content with LLM
        output_dir: Output directory
    
    Returns:
        Result dictionary with success status and metadata
    """
    try:
        # Set environment variables for overrides
        if template:
            os.environ["DEFAULT_TEMPLATE"] = template
        if num_slides != 7:
            os.environ["NUM_SLIDES"] = str(num_slides)
        
        # Create agent
        agent = PPTAgent(
            enrich_content=enrich_content,
            output_dir=output_dir
        )
        
        # Generate presentation
        result = agent.run(prompt)
        
        return result
        
    except Exception as e:
        logger.error(f"Presentation generation failed: {e}")
        return {
            "success": False,
            "error": str(e),
            "output_path": "",
            "num_slides": 0,
            "template": "",
            "steps": 0,
            "duration_s": 0,
            "errors": [str(e)]
        }