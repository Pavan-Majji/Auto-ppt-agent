"""
Slide Builder — Production-grade PPTX construction engine.

Design Philosophy:
    Each presentation picks ONE visual style (chosen by topic) and applies it
    consistently across all slides. Content sub-layouts rotate per slide so no
    two content slides look the same.

Visual Styles (6 total):
    accent_band     — Bold top colour bar, white body, numbered footer strip
    side_column     — Left-panel accent column with rotated title, wide content area
    card_stack      — Large numbered card top-left, title beside it, bullets below
    clean_edge      — Minimal white with accent border lines, very editorial
    full_header     — Full-width dark header block, lighter content zone
    corner_frame    — Dual-corner accent squares, side stripe, centred layout

Content Sub-Layouts (4 rotating):
    prose_list      — Standard full-width bullet list
    dual_column     — Two equal columns of bullets
    image_split     — Bullets left + styled image placeholder right
    spotlight       — First bullet in highlighted accent box, rest as list

Themes (5 colour palettes):
    ocean / ember / mint / slate / gold
"""
from __future__ import annotations
import random
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from core.logger import get_logger

logger = get_logger("slide_builder")

# ── Colour Palettes ────────────────────────────────────────────────────────────
PALETTES = {
    "ocean": {
        "dark":    RGBColor(0x0A, 0x29, 0x4A),
        "darker":  RGBColor(0x05, 0x14, 0x2E),
        "panel":   RGBColor(0x00, 0x4E, 0x7C),
        "vivid":   RGBColor(0x00, 0xB4, 0xD8),
        "light":   RGBColor(0x90, 0xE0, 0xEF),
        "fg":      RGBColor(0xFF, 0xFF, 0xFF),
        "sub_fg":  RGBColor(0x90, 0xE0, 0xEF),
        "body_fg": RGBColor(0xE0, 0xF7, 0xFF),
        "on_dark": RGBColor(0x0A, 0x29, 0x4A),
        "img_bg":  RGBColor(0x05, 0x3A, 0x5E),
        "h_font":  "Calibri",
        "b_font":  "Calibri",
    },
    "ember": {
        "dark":    RGBColor(0x1A, 0x1A, 0x2E),
        "darker":  RGBColor(0x10, 0x10, 0x20),
        "panel":   RGBColor(0x2A, 0x0A, 0x0A),
        "vivid":   RGBColor(0xE9, 0x4F, 0x37),
        "light":   RGBColor(0xF5, 0xA6, 0x23),
        "fg":      RGBColor(0xFF, 0xFF, 0xFF),
        "sub_fg":  RGBColor(0xF5, 0xA6, 0x23),
        "body_fg": RGBColor(0xF0, 0xF0, 0xF0),
        "on_dark": RGBColor(0x1A, 0x1A, 0x2E),
        "img_bg":  RGBColor(0x2E, 0x1A, 0x1A),
        "h_font":  "Arial Black",
        "b_font":  "Calibri",
    },
    "mint": {
        "dark":    RGBColor(0x0D, 0x1B, 0x1E),
        "darker":  RGBColor(0x07, 0x10, 0x13),
        "panel":   RGBColor(0x0F, 0x2A, 0x2E),
        "vivid":   RGBColor(0x02, 0xC3, 0x9A),
        "light":   RGBColor(0x80, 0xED, 0xC8),
        "fg":      RGBColor(0xFF, 0xFF, 0xFF),
        "sub_fg":  RGBColor(0x80, 0xED, 0xC8),
        "body_fg": RGBColor(0xD4, 0xF5, 0xEC),
        "on_dark": RGBColor(0x0D, 0x1B, 0x1E),
        "img_bg":  RGBColor(0x0A, 0x22, 0x28),
        "h_font":  "Trebuchet MS",
        "b_font":  "Calibri",
    },
    "slate": {
        "dark":    RGBColor(0x1E, 0x2A, 0x38),
        "darker":  RGBColor(0x12, 0x1A, 0x24),
        "panel":   RGBColor(0x2C, 0x3E, 0x50),
        "vivid":   RGBColor(0x3D, 0x9B, 0xE3),
        "light":   RGBColor(0xA8, 0xD8, 0xF0),
        "fg":      RGBColor(0xFF, 0xFF, 0xFF),
        "sub_fg":  RGBColor(0xA8, 0xD8, 0xF0),
        "body_fg": RGBColor(0xE8, 0xF4, 0xFB),
        "on_dark": RGBColor(0x1E, 0x2A, 0x38),
        "img_bg":  RGBColor(0x18, 0x24, 0x32),
        "h_font":  "Cambria",
        "b_font":  "Calibri",
    },
    "gold": {
        "dark":    RGBColor(0x1B, 0x2A, 0x4A),
        "darker":  RGBColor(0x0D, 0x1B, 0x33),
        "panel":   RGBColor(0x0D, 0x1B, 0x33),
        "vivid":   RGBColor(0xC8, 0xA2, 0x00),
        "light":   RGBColor(0xE8, 0xD0, 0x70),
        "fg":      RGBColor(0xFF, 0xFF, 0xFF),
        "sub_fg":  RGBColor(0xC8, 0xA2, 0x00),
        "body_fg": RGBColor(0xF0, 0xEC, 0xD8),
        "on_dark": RGBColor(0x1B, 0x2A, 0x4A),
        "img_bg":  RGBColor(0x0D, 0x1B, 0x33),
        "h_font":  "Georgia",
        "b_font":  "Calibri",
    },
}

BULLET_MARKS = ["▸", "◆", "●", "◉", "▹", "►", "✦"]
SUB_LAYOUTS  = ["prose_list", "dual_column", "image_split", "spotlight"]


# ── Low-level drawing helpers ─────────────────────────────────────────────────

def _bg(slide, color: RGBColor):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color

def _rect(slide, x, y, w, h, fill: RGBColor, border: RGBColor = None):
    s = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if border:
        s.line.color.rgb = border
        s.line.width = Pt(1)
    else:
        s.line.fill.background()
    return s

def _txt(slide, text, x, y, w, h, color, size,
         bold=False, font="Calibri", align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = str(text)
    r.font.color.rgb = color
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = font
    return tb, tf

def _run(para, text, color, size, bold=False, font="Calibri"):
    r = para.add_run()
    r.text = str(text)
    r.font.color.rgb = color
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = font
    return r

def _purge_placeholders(slide):
    tree = slide.shapes._spTree
    for ph in list(slide.placeholders):
        tree.remove(ph._element)

def _bullet_block(slide, x, y, w, h, items, pal, sym_offset=0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    sym = BULLET_MARKS[sym_offset % len(BULLET_MARKS)]
    for i, line in enumerate(items):
        line = str(line).strip() if line else ""
        if not line:
            continue
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(8)
        p.space_after  = Pt(6)
        _run(p, f"{sym}  ", pal["vivid"], 14, bold=True, font=pal["b_font"])
        _run(p, line, pal["body_fg"], 16, font=pal["b_font"])

def _img_box(slide, pal, x, y, w, h, caption="Visual"):
    _rect(slide, x, y, w, h, pal["img_bg"], border=pal["light"])
    _txt(slide, "🖼", x + w/2 - 0.5, y + h/2 - 0.7, 1.0, 0.8,
         pal["light"], 30, font="Segoe UI Emoji", align=PP_ALIGN.CENTER)
    _txt(slide, f"[ {caption} ]", x + 0.2, y + h/2 + 0.1, w - 0.4, 0.6,
         pal["light"], 12, align=PP_ALIGN.CENTER)
    _txt(slide, "Replace with actual image", x + 0.2, y + h - 0.4, w - 0.4, 0.35,
         pal["body_fg"], 8, align=PP_ALIGN.CENTER)

def _add_real_image(slide, image_data, x, y, w, h):
    """Add a real image from base64 data or URL."""
    try:
        if "data" in image_data and image_data["data"].startswith("data:image"):
            # Base64 image data
            import base64, io
            from PIL import Image
            header, encoded = image_data["data"].split(",", 1)
            image_bytes = base64.b64decode(encoded)
            image_stream = io.BytesIO(image_bytes)
            img = slide.shapes.add_picture(image_stream, Inches(x), Inches(y), Inches(w), Inches(h))
        elif "url" in image_data:
            # URL - download and add
            import urllib.request
            with urllib.request.urlopen(image_data["url"]) as response:
                image_stream = io.BytesIO(response.read())
                img = slide.shapes.add_picture(image_stream, Inches(x), Inches(y), Inches(w), Inches(h))
        # Add caption if available
        if "alt" in image_data:
            _txt(slide, image_data["alt"], x, y + h - 0.3, w, 0.25, 
                 RGBColor(0x66, 0x66, 0x66), 10, align=PP_ALIGN.CENTER)
    except Exception as e:
        logger.warning(f"Failed to add real image: {e}")
        # Fallback to placeholder
        _img_box(slide, {"img_bg": RGBColor(0xF0, 0xF0, 0xF0), "light": RGBColor(0xCC, 0xCC, 0xCC), "body_fg": RGBColor(0x66, 0x66, 0x66)}, x, y, w, h, "Image Failed")


# ── Content sub-layout renderer ───────────────────────────────────────────────

def _render_sub_layout(slide, items, pal, layout, top, h, left=0.4, w=12.5, with_image=False, image_data=None):
    if layout == "prose_list" or (not with_image and layout == "image_split"):
        _bullet_block(slide, left, top, w, h, items, pal)

    elif layout == "dual_column":
        mid   = len(items) // 2 + len(items) % 2
        col_w = (w - 0.3) / 2
        _bullet_block(slide, left,            top, col_w, h, items[:mid],  pal, 0)
        _bullet_block(slide, left + col_w + 0.3, top, col_w, h, items[mid:], pal, 2)

    elif layout == "image_split":
        bw = w * 0.56
        ix = left + bw + 0.25
        iw = w - bw - 0.25
        _bullet_block(slide, left, top, bw, h, items, pal)
        if image_data and image_data.get("status") == "ok":
            _add_real_image(slide, image_data, ix, top, iw, h)
        else:
            _img_box(slide, pal, ix, top, iw, h)

    elif layout == "spotlight":
        if items:
            bh = 1.5
            _rect(slide, left, top, w, bh, pal["vivid"])
            _txt(slide, items[0], left + 0.2, top + 0.1, w - 0.4, bh - 0.15,
                 pal["on_dark"], 18, bold=True, font=pal["b_font"],
                 anchor=MSO_ANCHOR.MIDDLE)
            if len(items) > 1:
                _bullet_block(slide, left, top + bh + 0.2, w,
                               h - bh - 0.2, items[1:], pal)


# ══════════════════════════════════════════════════════════════════════════════
# STYLE: accent_band
# ══════════════════════════════════════════════════════════════════════════════

def _title_accent_band(slide, title, subtitle, pal):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 0.2, 7.5, pal["vivid"])
    _rect(slide, 0, 6.6, 13.33, 0.9, pal["vivid"])
    _rect(slide, 12.4, 0, 0.93, 0.9, pal["light"])
    _txt(slide, title, 0.6, 1.5, 12.0, 2.6, pal["fg"], 46, bold=True, font=pal["h_font"])
    _rect(slide, 0.6, 4.25, 4.5, 0.06, pal["light"])
    _txt(slide, subtitle, 0.6, 4.45, 11.5, 1.4, pal["sub_fg"], 22, font=pal["b_font"])
    _txt(slide, "AUTO-GENERATED PRESENTATION", 0.5, 6.65, 9.0, 0.5, pal["fg"], 9,
         bold=True, font=pal["b_font"])

def _content_accent_band(slide, title, items, pal, num, sub, img=None):
    _bg(slide, pal["dark"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 1.5, pal["vivid"])
    strip = pal["light"] if num % 2 == 0 else pal["vivid"]
    _rect(slide, 0, 7.1, 13.33, 0.4, strip)
    pill = _rect(slide, 12.55, 0.52, 0.55, 0.45, pal["dark"])
    pp = pill.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    _run(pp, str(num), pal["light"], 11, bold=True, font=pal["h_font"])
    _txt(slide, title, 0.4, 0.1, 12.0, 1.3, pal["on_dark"], 30,
         bold=True, font=pal["h_font"], anchor=MSO_ANCHOR.MIDDLE)
    _render_sub_layout(slide, items, pal, sub, top=1.65, h=5.15,
                        with_image=(sub == "image_split"), image_data=img)

def _conclude_accent_band(slide, title, items, pal, num):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 0.15, pal["vivid"])
    _rect(slide, 0, 7.35, 13.33, 0.15, pal["vivid"])
    _txt(slide, title, 0.5, 0.3, 12.3, 1.5, pal["vivid"], 36, bold=True,
         font=pal["h_font"], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 2.0, 1.95, 9.33, 0.06, pal["light"])
    _bullet_block(slide, 1.5, 2.15, 10.33, 4.2, items, pal)
    pill = _rect(slide, 12.55, 0.25, 0.55, 0.45, pal["vivid"])
    pp2 = pill.text_frame.paragraphs[0]
    pp2.alignment = PP_ALIGN.CENTER
    _run(pp2, str(num), pal["fg"], 11, bold=True, font=pal["h_font"])


# ══════════════════════════════════════════════════════════════════════════════
# STYLE: side_column
# ══════════════════════════════════════════════════════════════════════════════

def _title_side_column(slide, title, subtitle, pal):
    _bg(slide, pal["dark"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 5.4, 7.5, pal["panel"])
    _rect(slide, 5.4, 0, 7.93, 7.5, pal["darker"])
    _rect(slide, 5.28, 0, 0.12, 7.5, pal["vivid"])
    _txt(slide, title, 0.3, 1.0, 4.9, 4.2, pal["fg"], 34, bold=True,
         font=pal["h_font"], anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 0.3, 6.2, 0.6, 0.6, pal["vivid"])
    _txt(slide, subtitle, 5.7, 2.5, 7.1, 2.5, pal["sub_fg"], 24,
         font=pal["b_font"], anchor=MSO_ANCHOR.MIDDLE)
    _txt(slide, "AUTO-GENERATED PRESENTATION", 5.7, 6.8, 6.0, 0.4,
         pal["light"], 9, bold=True, font=pal["b_font"])

def _content_side_column(slide, title, items, pal, num, sub, img=None):
    _bg(slide, pal["dark"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 3.8, 7.5, pal["panel"])
    _rect(slide, 3.8, 0, 0.12, 7.5, pal["vivid"])
    _txt(slide, f"{num:02d}", 0.2, 0.2, 3.3, 1.1, pal["vivid"], 52,
         bold=True, font=pal["h_font"])
    _txt(slide, title, 0.2, 1.4, 3.3, 5.5, pal["fg"], 20, bold=True,
         font=pal["h_font"], anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 0.3, 6.9, 0.5, 0.5, pal["light"])
    _render_sub_layout(slide, items, pal, sub, top=0.6, h=6.5,
                        left=4.2, w=8.8, with_image=(sub == "image_split"), image_data=img)

def _conclude_side_column(slide, title, items, pal, num):
    _bg(slide, pal["dark"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 7.5, pal["panel"])
    _rect(slide, 1.5, 1.0, 10.33, 0.12, pal["vivid"])
    _txt(slide, title, 1.5, 1.25, 10.33, 1.5, pal["vivid"], 38, bold=True,
         font=pal["h_font"], align=PP_ALIGN.CENTER)
    _rect(slide, 1.5, 2.85, 10.33, 0.06, pal["light"])
    _bullet_block(slide, 2.0, 3.05, 9.33, 3.8, items, pal)
    _txt(slide, f"Slide {num}", 0.5, 6.9, 5.0, 0.4, pal["light"], 10, font=pal["b_font"])


# ══════════════════════════════════════════════════════════════════════════════
# STYLE: card_stack
# ══════════════════════════════════════════════════════════════════════════════

def _title_card_stack(slide, title, subtitle, pal):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 4.3, pal["vivid"])
    _rect(slide, 0, 4.0, 13.33, 0.45, pal["light"])
    _txt(slide, title, 0.6, 0.5, 12.0, 3.3, pal["on_dark"], 44, bold=True,
         font=pal["h_font"], anchor=MSO_ANCHOR.MIDDLE)
    _txt(slide, subtitle, 0.6, 4.65, 12.0, 1.6, pal["sub_fg"], 24, font=pal["b_font"])
    _rect(slide, 0.6, 6.55, 2.0, 0.06, pal["light"])
    _txt(slide, "AUTO-GENERATED PRESENTATION", 0.6, 6.7, 9.0, 0.5,
         pal["light"], 9, bold=True, font=pal["b_font"])

def _content_card_stack(slide, title, items, pal, num, sub, img=None):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 2.05, pal["vivid"])
    _rect(slide, 0, 2.05, 13.33, 0.12, pal["light"])
    _txt(slide, title, 0.4, 0.12, 12.0, 1.8, pal["on_dark"], 30,
         bold=True, font=pal["h_font"], anchor=MSO_ANCHOR.MIDDLE)
    badge = _rect(slide, 12.1, 0.58, 0.9, 0.9, pal["darker"])
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    _run(bp, str(num), pal["light"], 18, bold=True, font=pal["h_font"])
    _render_sub_layout(slide, items, pal, sub, top=2.3, h=4.8, with_image=(sub == "image_split"), image_data=img)

def _conclude_card_stack(slide, title, items, pal, num):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 2.9, pal["light"])
    _txt(slide, title, 0.5, 0.2, 12.3, 2.5, pal["on_dark"], 36, bold=True,
         font=pal["h_font"], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 0, 2.9, 13.33, 0.15, pal["vivid"])
    _bullet_block(slide, 1.5, 3.25, 10.33, 3.8, items, pal)


# ══════════════════════════════════════════════════════════════════════════════
# STYLE: clean_edge
# ══════════════════════════════════════════════════════════════════════════════

def _title_clean_edge(slide, title, subtitle, pal):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 0.14, pal["vivid"])
    _txt(slide, title, 1.0, 1.9, 11.3, 2.4, pal["fg"], 46, bold=True, font=pal["h_font"])
    _rect(slide, 1.0, 4.38, 8.0, 0.08, pal["vivid"])
    _rect(slide, 1.0, 4.56, 2.5, 0.06, pal["light"])
    _txt(slide, subtitle, 1.0, 4.75, 11.3, 1.5, pal["sub_fg"], 22, font=pal["b_font"])
    _rect(slide, 0, 7.38, 13.33, 0.12, pal["light"])
    _txt(slide, "AUTO-GENERATED PRESENTATION", 1.0, 7.08, 8.0, 0.35,
         pal["light"], 9, bold=True, font=pal["b_font"])

def _content_clean_edge(slide, title, items, pal, num, sub, img=None):
    light = RGBColor(0xF2, 0xF2, 0xF2) if pal["dark"] == RGBColor(0x1E, 0x2A, 0x38) else pal["dark"]
    _bg(slide, light)
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 0.08, pal["vivid"])
    _txt(slide, title, 0.6, 0.22, 11.5, 1.25, pal["dark"], 32, bold=True, font=pal["h_font"])
    _rect(slide, 0.6, 1.52, 9.0, 0.07, pal["vivid"])
    _rect(slide, 0.6, 1.67, 3.5, 0.05, pal["light"])
    _txt(slide, str(num), 12.35, 0.32, 0.8, 0.8, pal["vivid"], 22,
         bold=True, font=pal["h_font"], align=PP_ALIGN.CENTER)
    _rect(slide, 0, 7.4, 13.33, 0.1, pal["light"])
    # override body_fg for light bg
    dark_pal = dict(pal, body_fg=pal["dark"], vivid=pal["panel"])
    _render_sub_layout(slide, items, dark_pal, sub, top=2.0, h=5.0, with_image=(sub == "image_split"), image_data=img)

def _conclude_clean_edge(slide, title, items, pal, num):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 0.14, pal["vivid"])
    _rect(slide, 0, 7.36, 13.33, 0.14, pal["light"])
    _txt(slide, title, 0.5, 0.3, 12.3, 1.6, pal["vivid"], 36, bold=True,
         font=pal["h_font"], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 2.0, 2.0, 9.33, 0.06, pal["light"])
    _bullet_block(slide, 1.5, 2.2, 10.33, 4.0, items, pal)


# ══════════════════════════════════════════════════════════════════════════════
# STYLE: full_header
# ══════════════════════════════════════════════════════════════════════════════

def _title_full_header(slide, title, subtitle, pal):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 3.9, pal["vivid"])
    _txt(slide, title, 0.5, 0.3, 12.3, 3.3, pal["on_dark"], 42, bold=True,
         font=pal["h_font"], anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 0, 3.9, 13.33, 0.14, pal["light"])
    _txt(slide, subtitle, 0.5, 4.15, 12.0, 1.9, pal["sub_fg"], 24, font=pal["b_font"])
    _rect(slide, 0, 6.95, 13.33, 0.55, pal["panel"])
    _txt(slide, "AUTO-GENERATED PRESENTATION", 0.5, 7.0, 9.0, 0.45,
         pal["light"], 9, bold=True, font=pal["b_font"])

def _content_full_header(slide, title, items, pal, num, sub, img=None):
    _bg(slide, pal["dark"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 2.15, pal["light"])
    _rect(slide, 0, 0, 0.5, 2.15, pal["vivid"])
    _txt(slide, title, 0.7, 0.12, 11.8, 1.92, pal["on_dark"], 30,
         bold=True, font=pal["h_font"], anchor=MSO_ANCHOR.MIDDLE)
    circ = _rect(slide, 12.42, 2.25, 0.7, 0.7, pal["vivid"])
    cp = circ.text_frame.paragraphs[0]
    cp.alignment = PP_ALIGN.CENTER
    _run(cp, str(num), pal["fg"], 13, bold=True, font=pal["h_font"])
    _rect(slide, 0, 7.2, 13.33, 0.3, pal["vivid"])
    _render_sub_layout(slide, items, pal, sub, top=2.35, h=4.65, with_image=(sub == "image_split"), image_data=img)

def _conclude_full_header(slide, title, items, pal, num):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 0, 0, 13.33, 3.0, pal["light"])
    _txt(slide, title, 0.5, 0.15, 12.3, 2.7, pal["on_dark"], 36, bold=True,
         font=pal["h_font"], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 0, 3.0, 13.33, 0.14, pal["vivid"])
    _bullet_block(slide, 1.5, 3.3, 10.33, 3.8, items, pal)


# ══════════════════════════════════════════════════════════════════════════════
# STYLE: corner_frame
# ══════════════════════════════════════════════════════════════════════════════

def _title_corner_frame(slide, title, subtitle, pal):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 12.73, 0, 0.6, 7.5, pal["vivid"])
    _rect(slide, 12.33, 0, 0.4, 7.5, pal["light"])
    _rect(slide, 0, 6.8, 12.33, 0.7, pal["panel"])
    _txt(slide, title, 0.6, 1.3, 11.5, 2.9, pal["fg"], 44, bold=True, font=pal["h_font"])
    _rect(slide, 0.6, 4.3, 6.0, 0.07, pal["vivid"])
    _txt(slide, subtitle, 0.6, 4.5, 11.0, 1.5, pal["sub_fg"], 22, font=pal["b_font"])
    _txt(slide, "AUTO-GENERATED PRESENTATION", 0.6, 6.88, 8.0, 0.45,
         pal["light"], 9, bold=True, font=pal["b_font"])

def _content_corner_frame(slide, title, items, pal, num, sub, img=None):
    _bg(slide, pal["dark"])
    _purge_placeholders(slide)
    _rect(slide, 12.73, 0, 0.6, 7.5, pal["vivid"])
    _rect(slide, 12.33, 0, 0.4, 7.5, pal["panel"])
    _rect(slide, 0, 0, 12.33, 1.5, pal["vivid"])
    _txt(slide, title, 0.35, 0.1, 11.7, 1.3, pal["fg"], 30, bold=True,
         font=pal["h_font"], anchor=MSO_ANCHOR.MIDDLE)
    _txt(slide, str(num), 12.38, 3.25, 0.55, 1.0, pal["light"], 18,
         bold=True, font=pal["h_font"], align=PP_ALIGN.CENTER)
    _rect(slide, 0, 7.2, 12.33, 0.3, pal["light"])
    _render_sub_layout(slide, items, pal, sub, top=1.65, h=5.25,
                        left=0.4, w=11.7, with_image=(sub == "image_split"), image_data=img)

def _conclude_corner_frame(slide, title, items, pal, num):
    _bg(slide, pal["darker"])
    _purge_placeholders(slide)
    _rect(slide, 12.73, 0, 0.6, 7.5, pal["vivid"])
    _rect(slide, 12.33, 0, 0.4, 7.5, pal["panel"])
    _rect(slide, 0, 0, 12.33, 0.15, pal["vivid"])
    _rect(slide, 0, 7.35, 12.33, 0.15, pal["light"])
    _txt(slide, title, 0.6, 0.3, 11.0, 1.5, pal["vivid"], 36, bold=True,
         font=pal["h_font"], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 1.5, 2.0, 9.0, 0.06, pal["light"])
    _bullet_block(slide, 1.5, 2.15, 9.5, 4.3, items, pal)


# ── Dispatch tables ────────────────────────────────────────────────────────────
_TITLE_FNS = {
    "accent_band":  _title_accent_band,
    "side_column":  _title_side_column,
    "card_stack":   _title_card_stack,
    "clean_edge":   _title_clean_edge,
    "full_header":  _title_full_header,
    "corner_frame": _title_corner_frame,
}
_CONTENT_FNS = {
    "accent_band":  lambda slide, title, items, pal, num, sub, img=None: _content_accent_band(slide, title, items, pal, num, sub, img),
    "side_column":  lambda slide, title, items, pal, num, sub, img=None: _content_side_column(slide, title, items, pal, num, sub, img),
    "card_stack":   lambda slide, title, items, pal, num, sub, img=None: _content_card_stack(slide, title, items, pal, num, sub, img),
    "clean_edge":   lambda slide, title, items, pal, num, sub, img=None: _content_clean_edge(slide, title, items, pal, num, sub, img),
    "full_header":  lambda slide, title, items, pal, num, sub, img=None: _content_full_header(slide, title, items, pal, num, sub, img),
    "corner_frame": lambda slide, title, items, pal, num, sub, img=None: _content_corner_frame(slide, title, items, pal, num, sub, img),
}
_CONCLUDE_FNS = {
    "accent_band":  _conclude_accent_band,
    "side_column":  _conclude_side_column,
    "card_stack":   _conclude_card_stack,
    "clean_edge":   _conclude_clean_edge,
    "full_header":  _conclude_full_header,
    "corner_frame": _conclude_corner_frame,
}

# Map our template names → (style, palette)
_TEMPLATE_MAP = {
    "modern_minimal":        ("clean_edge",   "slate"),
    "startup_pitch":         ("accent_band",  "ember"),
    "education_visual":      ("card_stack",   "mint"),
    "dark_tech":             ("corner_frame", "ocean"),
    "corporate_professional":("full_header",  "gold"),
    "academic_clean":        ("side_column",  "gold"),
}


# ── SlideBuilder ──────────────────────────────────────────────────────────────

class SlideBuilder:
    def __init__(self, template_name: str = "modern_minimal"):
        style_key, pal_key = _TEMPLATE_MAP.get(template_name, ("clean_edge", "slate"))
        self._style = style_key
        self._pal   = PALETTES[pal_key]
        self._sub_cursor = 0      # rotates through SUB_LAYOUTS
        self._slide_count = 0

        self.prs = Presentation()
        self.prs.slide_width  = Inches(13.333)
        self.prs.slide_height = Inches(7.5)
        logger.info(f"SlideBuilder: style={style_key}, palette={pal_key}")

    def _blank(self):
        return self.prs.slides.add_slide(self.prs.slide_layouts[6])

    def _next_sub(self, force_image=False) -> str:
        sub = SUB_LAYOUTS[self._sub_cursor % len(SUB_LAYOUTS)]
        self._sub_cursor += 1
        if force_image:
            return "image_split"
        return sub

    # ── Public slide adders ───────────────────────────────────────────────────

    def add_title_slide(self, title: str, subtitle: str = "", presenter: str = ""):
        slide = self._blank()
        self._slide_count += 1
        full_sub = subtitle if subtitle else presenter
        _TITLE_FNS[self._style](slide, title, full_sub, self._pal)
        logger.debug(f"  [title] {title}")
        return slide

    def add_overview_slide(self, title: str, items: list[str], slide_number: int = 1):
        """Agenda/overview — always uses prose list, numbered items."""
        slide = self._blank()
        self._slide_count += 1
        
        # Hard truncate to prevent text overflow from hallucinated blocks
        items_clean = [i for i in items if i and len(i) > 3][:6]
        
        _CONTENT_FNS[self._style](slide, title, items_clean, self._pal, slide_number, "prose_list")
        logger.debug(f"  [overview] {title}")
        return slide

    def add_content_slide(self, title: str, content: str, slide_number: int = 1, image_data=None):
        raw_items = [l.strip().lstrip("•-*▸◆●◉▹").strip() for l in content.split("\n") if l.strip()]
        # Hard limit to 6 high-quality bullets to prevent any possible shape overflow
        items = [i for i in raw_items if len(i) > 5][:6]
        
        slide = self._blank()
        self._slide_count += 1
        sub = self._next_sub(force_image=bool(image_data))
        _CONTENT_FNS[self._style](slide, title, items, self._pal, slide_number, sub, image_data)
        logger.debug(f"  [content/{sub}] {title}")
        return slide

    def add_two_column_slide(self, title: str,
                              left_title: str, left_content: str,
                              right_title: str, right_content: str,
                              slide_number: int = 1):
        left  = [l.strip().lstrip("•-").strip() for l in left_content.split("\n") if l.strip()][:5]
        right = [l.strip().lstrip("•-").strip() for l in right_content.split("\n") if l.strip()][:5]
        merged = [f"◀ {i}" for i in left] + [f"▶ {i}" for i in right]
        
        # Hard truncate layout just in case
        merged = merged[:8]
        
        slide = self._blank()
        self._slide_count += 1
        _CONTENT_FNS[self._style](slide, title, merged, self._pal, slide_number, "dual_column")
        logger.debug(f"  [two_col] {title}")
        return slide

    def add_stats_slide(self, title: str, stats: list[dict], slide_number: int = 1):
        items = [f"{s.get('value','—')}  —  {s.get('label','')} : {s.get('desc','')}"
                 for s in stats[:5]]
        slide = self._blank()
        self._slide_count += 1
        _CONTENT_FNS[self._style](slide, title, items, self._pal, slide_number, "spotlight")
        logger.debug(f"  [stats] {title}")
        return slide

    def add_timeline_slide(self, title: str, events: list[dict], slide_number: int = 1):
        items = [f"{e.get('year','?')}  ▸  {e.get('event','')} — {e.get('detail','')}"
                 for e in events[:6]]
        slide = self._blank()
        self._slide_count += 1
        _CONTENT_FNS[self._style](slide, title, items, self._pal, slide_number, "prose_list")
        logger.debug(f"  [timeline] {title}")
        return slide

    def add_quote_slide(self, quote: str, author: str = "", context: str = "",
                         slide_number: int = 1):
        items = [f'"{quote}"', f"— {author}" if author else "", context]
        slide = self._blank()
        self._slide_count += 1
        _CONTENT_FNS[self._style](slide, "Key Insight", [i for i in items if i],
                                   self._pal, slide_number, "spotlight")
        logger.debug(f"  [quote]")
        return slide

    def add_conclusion_slide(self, title: str, takeaways: list[str],
                              cta: str = "", slide_number: int = 1):
        items = takeaways[:6]
        if cta:
            items = items + [f"→ {cta}"]
        slide = self._blank()
        self._slide_count += 1
        _CONCLUDE_FNS[self._style](slide, title, items, self._pal, slide_number)
        logger.debug(f"  [conclusion] {title}")
        return slide

    # ── Save ──────────────────────────────────────────────────────────────────

    def save(self, filepath: str) -> str:
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        self.prs.save(filepath)
        kb = Path(filepath).stat().st_size // 1024
        logger.info(f"Saved: {filepath} ({kb} KB, {self._slide_count} slides)")
        return filepath
