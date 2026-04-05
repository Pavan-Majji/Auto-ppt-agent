"""
Design Engine — loads templates and provides colour/font helpers.
"""
from __future__ import annotations
import json
from pathlib import Path
from pptx.util import Pt
from pptx.dml.color import RGBColor
from core.config import AVAILABLE_TEMPLATES, DEFAULT_TEMPLATE
from core.logger import get_logger

logger = get_logger("design_engine")

TEMPLATE_FILE = Path(__file__).parent.parent / "design" / "templates" / "templates.json"


def _hex(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


class DesignEngine:
    def __init__(self, template_name: str = DEFAULT_TEMPLATE):
        self.template_name = template_name if template_name in AVAILABLE_TEMPLATES else DEFAULT_TEMPLATE
        self._templates = self._load_templates()
        self.theme = self._templates.get(self.template_name, self._templates[DEFAULT_TEMPLATE])
        logger.info(f"Design engine loaded: {self.theme['name']}")

    def _load_templates(self) -> dict:
        if TEMPLATE_FILE.exists():
            return json.loads(TEMPLATE_FILE.read_text())
        raise FileNotFoundError(f"Template file not found: {TEMPLATE_FILE}")

    @property
    def bg(self) -> RGBColor: return _hex(self.theme["bg_color"])
    @property
    def title(self) -> RGBColor: return _hex(self.theme["title_color"])
    @property
    def subtitle(self) -> RGBColor: return _hex(self.theme["subtitle_color"])
    @property
    def body(self) -> RGBColor: return _hex(self.theme["body_color"])
    @property
    def accent(self) -> RGBColor: return _hex(self.theme["accent_color"])
    @property
    def secondary(self) -> RGBColor: return _hex(self.theme["secondary_color"])
    @property
    def dark_bg(self) -> RGBColor: return _hex(self.theme["dark_slide_bg"])
    @property
    def dark_text(self) -> RGBColor: return _hex(self.theme["dark_slide_text"])
    @property
    def header_font(self) -> str: return self.theme["header_font"]
    @property
    def body_font(self) -> str: return self.theme["body_font"]
    @property
    def title_size(self) -> Pt: return Pt(self.theme["title_size"])
    @property
    def body_size(self) -> Pt: return Pt(self.theme["body_size"])

    def info(self) -> dict:
        return {"template": self.template_name, "name": self.theme["name"],
                "description": self.theme["description"]}
