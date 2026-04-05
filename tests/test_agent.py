"""
Tests for Auto-PPT Agent
Run with: python -m pytest tests/ -v
Or:       python tests/test_agent.py
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from pathlib import Path


class TestDesignEngine(unittest.TestCase):
    def test_load_templates(self):
        from presentation_engine.design_engine import DesignEngine
        engine = DesignEngine("modern_minimal")
        self.assertEqual(engine.template_name, "modern_minimal")
        self.assertIsNotNone(engine.bg)
        self.assertIsNotNone(engine.accent)

    def test_all_templates_load(self):
        from presentation_engine.design_engine import DesignEngine
        from core.config import AVAILABLE_TEMPLATES
        for t in AVAILABLE_TEMPLATES:
            engine = DesignEngine(t)
            self.assertIsNotNone(engine.theme)

    def test_invalid_template_falls_back(self):
        from presentation_engine.design_engine import DesignEngine
        engine = DesignEngine("nonexistent_template")
        self.assertEqual(engine.template_name, "modern_minimal")


class TestSlideBuilder(unittest.TestCase):
    def setUp(self):
        from presentation_engine.slide_builder import SlideBuilder
        self.builder = SlideBuilder("modern_minimal")
        self.out = "/tmp/test_output.pptx"

    def test_title_slide(self):
        self.builder.add_title_slide("Test Title", "Test Subtitle")
        self.assertEqual(self.builder._slide_count, 1)

    def test_content_slide(self):
        self.builder.add_content_slide("Content Slide", "• Point 1\n• Point 2\n• Point 3")
        self.assertEqual(self.builder._slide_count, 1)

    def test_two_column_slide(self):
        self.builder.add_two_column_slide(
            "Comparison", "Left Side", "• A\n• B", "Right Side", "• C\n• D"
        )
        self.assertEqual(self.builder._slide_count, 1)

    def test_stats_slide(self):
        stats = [{"value": "95%", "label": "Accuracy", "desc": "Test metric"}]
        self.builder.add_stats_slide("Key Stats", stats)
        self.assertEqual(self.builder._slide_count, 1)

    def test_timeline_slide(self):
        events = [{"year": "2020", "event": "Event A", "detail": "Detail"}]
        self.builder.add_timeline_slide("Timeline", events)
        self.assertEqual(self.builder._slide_count, 1)

    def test_conclusion_slide(self):
        self.builder.add_conclusion_slide("Summary", ["Point 1", "Point 2"], "Thank you!")
        self.assertEqual(self.builder._slide_count, 1)

    def test_save(self):
        self.builder.add_title_slide("Test", "Sub")
        saved = self.builder.save(self.out)
        self.assertTrue(Path(saved).exists())
        size = Path(saved).stat().st_size
        self.assertGreater(size, 1000)

    def tearDown(self):
        if Path(self.out).exists():
            Path(self.out).unlink()


class TestLayoutManager(unittest.TestCase):
    def test_detect_title(self):
        from presentation_engine.layout_manager import detect_slide_type
        self.assertEqual(detect_slide_type({"type": "title"}), "title")

    def test_detect_by_title_keyword(self):
        from presentation_engine.layout_manager import detect_slide_type
        self.assertEqual(detect_slide_type({"title": "Timeline of Events"}), "timeline")
        self.assertEqual(detect_slide_type({"title": "Key Statistics"}), "stats")
        self.assertEqual(detect_slide_type({"title": "Comparison of Methods"}), "two_column")

    def test_build_full_deck(self):
        from presentation_engine.slide_builder import SlideBuilder
        from presentation_engine.layout_manager import build_slide
        builder = SlideBuilder("education_visual")
        slides = [
            {"slide_number": 1, "type": "title",      "title": "Test", "subtitle": "Sub"},
            {"slide_number": 2, "type": "overview",   "title": "Agenda", "items": ["A","B","C"]},
            {"slide_number": 3, "type": "content",    "title": "Body",   "content": "• Point 1\n• Point 2"},
            {"slide_number": 4, "type": "conclusion", "title": "End",    "takeaways": ["T1","T2"]},
        ]
        for s in slides:
            build_slide(builder, s, s["slide_number"])
        out = "/tmp/test_full_deck.pptx"
        builder.save(out)
        self.assertTrue(Path(out).exists())
        Path(out).unlink()


class TestMCPServers(unittest.TestCase):
    def test_ppt_server_list_templates(self):
        from mcp_servers.ppt_server import list_templates
        result = list_templates()
        self.assertEqual(result["status"], "ok")
        self.assertIn("modern_minimal", result["templates"])

    def test_filesystem_server(self):
        from mcp_servers.filesystem_server import ensure_directory, list_files
        ensure_directory("/tmp/test_mcp_fs")
        result = list_files("/tmp/test_mcp_fs")
        self.assertEqual(result["status"], "ok")

    def test_template_server(self):
        from mcp_servers.template_server import recommend_template, get_template
        r1 = recommend_template("machine learning tech")
        self.assertEqual(r1["status"], "ok")
        self.assertEqual(r1["template"], "dark_tech")

        r2 = recommend_template("startup pitch")
        self.assertEqual(r2["template"], "startup_pitch")

        r3 = get_template("modern_minimal")
        self.assertEqual(r3["status"], "ok")

    def test_search_server_fallback(self):
        from mcp_servers.web_search_server import web_search
        result = web_search("test query")
        self.assertEqual(result["status"], "ok")
        self.assertIn("results", result)

    def test_image_server_placeholder(self):
        from mcp_servers.image_server import search_image
        result = search_image("space stars")
        self.assertEqual(result["status"], "ok")


class TestPlanner(unittest.TestCase):
    def test_fallback_plan(self):
        from core.llm import LLMClient
        from agent.planner import Planner
        from agent.memory import AgentMemory
        # Use fallback mode (no API key)
        llm = LLMClient()
        llm._client = None  # force fallback
        planner = Planner(llm)
        memory  = AgentMemory()
        plan    = planner.plan("Create a presentation on black holes", memory)
        self.assertIn("slides", plan)
        self.assertGreater(len(plan["slides"]), 0)
        self.assertEqual(plan["slides"][0]["type"], "title")
        self.assertEqual(plan["slides"][-1]["type"], "conclusion")


class TestFullAgent(unittest.TestCase):
    def test_end_to_end_no_llm(self):
        """Full pipeline test without LLM (uses fallback planning)."""
        from agent.ppt_agent import PPTAgent
        agent = PPTAgent(enrich_content=False, output_dir="/tmp/ppt_agent_test")
        # Patch LLM to use fallback
        agent.llm._client = None
        result = agent.run("Create a presentation on renewable energy")
        self.assertTrue(result["success"])
        self.assertTrue(Path(result["output_path"]).exists())
        size = Path(result["output_path"]).stat().st_size
        self.assertGreater(size, 5000)
        print(f"\n  Generated: {result['output_path']} ({size//1024} KB)")
        print(f"  Slides: {result['num_slides']}, Steps: {result['steps']}")


if __name__ == "__main__":
    print("=" * 60)
    print("  Auto-PPT Agent — Test Suite")
    print("=" * 60)
    unittest.main(verbosity=2)
