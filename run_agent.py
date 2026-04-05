#!/usr/bin/env python3
"""
Auto-PPT Agent — Main Entry Point
===================================
Usage:
    python run_agent.py "Create a 7-slide presentation on the life cycle of stars for 6th grade"
    python run_agent.py --template dark_tech "Introduction to Machine Learning"
    python run_agent.py --no-enrich "Quick overview of Python"
    python run_agent.py --demo      (runs a built-in demo)
"""
from __future__ import annotations
import sys, os, argparse

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api import generate_presentation
from core.logger import print_section, print_success, print_error, get_logger

logger = get_logger("run_agent")


DEMO_PROMPTS = [
    "Create a 7-slide presentation on the life cycle of a star for 6th grade students",
    "Build a startup pitch deck for an AI-powered personal finance app",
    "Make a presentation on the history of the Roman Empire",
    "Create slides on Machine Learning fundamentals for software developers",
    "Design a corporate quarterly business review presentation",
]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Auto-PPT Agent — Generate beautiful presentations autonomously",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_agent.py "Create a presentation on climate change"
  python run_agent.py --template dark_tech "Introduction to Kubernetes"
  python run_agent.py --no-enrich --output my_slides "Quick AI overview"
  python run_agent.py --demo
        """
    )
    parser.add_argument("prompt", nargs="?", help="Presentation prompt")
    parser.add_argument("--template", choices=[
        "modern_minimal","startup_pitch","education_visual",
        "dark_tech","corporate_professional","academic_clean"
    ], help="Force a specific visual template")
    parser.add_argument("--no-enrich", action="store_true",
                        help="Skip LLM content enrichment (faster, uses plan content as-is)")
    parser.add_argument("--num-slides", type=int, default=7,
                        help="Number of slides to generate (default: 7)")
    parser.add_argument("--output", default="output/generated_ppt",
                        help="Output directory (default: output/generated_ppt)")
    parser.add_argument("--demo", action="store_true",
                        help="Run a demo with a preset prompt")
    parser.add_argument("--list-demos", action="store_true",
                        help="List available demo prompts")
    return parser.parse_args()


def main(prompt: str = None, num_slides: int = 7):
    if prompt is None:
        args = parse_args()

        if args.list_demos:
            print("\n📋 Available Demo Prompts:")
            for i, p in enumerate(DEMO_PROMPTS, 1):
                print(f"  {i}. {p}")
            return

        if args.demo:
            prompt = DEMO_PROMPTS[0]
            print(f"\n🎬 Running demo: {prompt}\n")
        elif args.prompt:
            prompt = args.prompt
        else:
            # Interactive mode
            print_section("🤖 AUTO-PPT AGENT")
            print("Enter your presentation request (or 'demo' for a preset example):")
            prompt = input("> ").strip()
            if prompt.lower() == "demo":
                prompt = DEMO_PROMPTS[0]
            if not prompt:
                print_error("No prompt provided.")
                sys.exit(1)

        # Use num_slides from args if provided, else default
        if hasattr(args, 'num_slides') and args.num_slides:
            num_slides = args.num_slides
    else:
        # Called from Streamlit or API
        pass

    # Use API function
    result = generate_presentation(
        prompt=prompt,
        num_slides=args.num_slides if 'args' in locals() else 7,
        template=getattr(args, 'template', None) if 'args' in locals() else None,
        enrich_content=not (hasattr(args, 'no_enrich') and args.no_enrich) if 'args' in locals() else True,
        output_dir=getattr(args, 'output', 'output/generated_ppt') if 'args' in locals() else 'output/generated_ppt'
    )

    # Report
    print_section("📊 RESULT SUMMARY")
    if result["success"]:
        print_success(f"Presentation generated successfully!")
        print(f"  📁 File:     {result['output_path']}")
        print(f"  🎨 Template: {result['template']}")
        print(f"  📑 Slides:   {result['num_slides']}")
        print(f"  ⚡ Steps:    {result['steps']}")
        print(f"  ⏱  Duration: {result['duration_s']}s")
        if result.get("errors"):
            print(f"  ⚠️  Warnings: {len(result['errors'])}")
            for e in result["errors"]:
                print(f"     - {e}")
    else:
        print_error(f"Generation failed: {result.get('error', 'Unknown error')}")
        for e in result.get("errors", []):
            print(f"  - {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
