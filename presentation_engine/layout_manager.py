"""
Layout Manager — selects the best slide layout for each slide in the plan.
"""
from __future__ import annotations
import re

# Slide type keywords for auto-detection
_TYPE_MAP = {
    "title":       ["title", "cover", "intro", "opening"],
    "overview":    ["overview", "agenda", "outline", "contents", "table of"],
    "stats":       ["stats", "statistics", "numbers", "data", "metrics", "facts"],
    "timeline":    ["timeline", "history", "chronology", "evolution", "milestones"],
    "two_column":  ["compare", "comparison", "versus", "vs", "pros and cons",
                    "advantages", "differences", "two column"],
    "quote":       ["quote", "quotation", "key insight", "highlight"],
    "conclusion":  ["conclusion", "summary", "takeaways", "wrap", "closing", "thank"],
}


def detect_slide_type(slide_dict: dict) -> str:
    """Infer slide type from keys and title if not explicitly provided."""
    explicit = slide_dict.get("type", "").lower()
    if explicit in _TYPE_MAP or explicit == "content":
        return explicit

    title = slide_dict.get("title", "").lower()
    for slide_type, keywords in _TYPE_MAP.items():
        for kw in keywords:
            if kw in title:
                return slide_type
    return "content"


def build_slide(builder, slide_dict: dict, slide_number: int) -> None:
    """Dispatch to the correct SlideBuilder method."""
    slide_type = detect_slide_type(slide_dict)
    title   = slide_dict.get("title", "Slide")
    content = slide_dict.get("content", "")

    if slide_type == "title":
        builder.add_title_slide(
            title=title,
            subtitle=slide_dict.get("subtitle", content[:120] if content else ""),
            presenter=slide_dict.get("presenter", ""),
        )

    elif slide_type == "overview":
        items = slide_dict.get("items", [])
        if not items:
            items = [l.strip().lstrip("•-").strip() for l in content.split("\n") if l.strip()]
        builder.add_overview_slide(title=title, items=items, slide_number=slide_number)

    elif slide_type == "stats":
        stats = slide_dict.get("stats", [])
        if not stats:
            # Auto-generate placeholder stats from content
            lines = [l.strip().lstrip("•-").strip() for l in content.split("\n") if l.strip()]
            for line in lines[:4]:
                m = re.search(r"(\d[\d,.%+xX×]*)", line)
                value = m.group(1) if m else "—"
                label = re.sub(r"\d[\d,.%+xX×]*", "", line).strip()[:30]
                stats.append({"value": value, "label": label, "desc": ""})
        builder.add_stats_slide(title=title, stats=stats, slide_number=slide_number)

    elif slide_type == "timeline":
        events = slide_dict.get("events", [])
        if not events:
            lines = [l.strip().lstrip("•-").strip() for l in content.split("\n") if l.strip()]
            for line in lines[:5]:
                m = re.search(r"(\d{4})", line)
                year  = m.group(1) if m else ""
                event = re.sub(r"\d{4}:?", "", line).strip()[:50]
                events.append({"year": year, "event": event, "detail": ""})
        builder.add_timeline_slide(title=title, events=events, slide_number=slide_number)

    elif slide_type == "two_column":
        left_title   = slide_dict.get("left_title",   "Left")
        right_title  = slide_dict.get("right_title",  "Right")
        left_content = slide_dict.get("left_content", "")
        right_content= slide_dict.get("right_content","")
        # Fall back: split content in half
        if not left_content and content:
            lines = [l.strip() for l in content.split("\n") if l.strip()]
            mid   = len(lines) // 2
            left_content  = "\n".join(lines[:mid])
            right_content = "\n".join(lines[mid:])
        builder.add_two_column_slide(
            title=title,
            left_title=left_title, left_content=left_content,
            right_title=right_title, right_content=right_content,
            slide_number=slide_number,
        )

    elif slide_type == "quote":
        builder.add_quote_slide(
            quote=slide_dict.get("quote", content),
            author=slide_dict.get("author", ""),
            context=slide_dict.get("context", ""),
            slide_number=slide_number,
        )

    elif slide_type == "conclusion":
        takeaways = slide_dict.get("takeaways", [])
        if not takeaways:
            takeaways = [l.strip().lstrip("•-").strip() for l in content.split("\n") if l.strip()]
        builder.add_conclusion_slide(
            title=title,
            takeaways=takeaways,
            cta=slide_dict.get("cta", ""),
            slide_number=slide_number,
        )

    else:  # default: content
        image_data = slide_dict.get("image")
        builder.add_content_slide(title=title, content=content, slide_number=slide_number, image_data=image_data)
