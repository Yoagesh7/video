"""
ppt_generator.py
================
Generates a professional PowerPoint presentation from a structured lecture script.

Takes the output of the Local LLM prototype and creates slides:
  1. Title Slide        -- topic + subtitle
  2. Introduction Slide -- opening content
  3. Key Points Slides  -- one slide per bullet point
  4. Conclusion Slide   -- summary + closing
  5. Thank You Slide    -- end card

Pure Python + python-pptx. No external APIs.
"""

import os
import re
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn

# Path to SNS logo (placed next to this script)
SNS_LOGO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "SNS Institutions Logo.png")


# ---------------------------------------------------------------------------
#  COLOR SCHEME (clean white professional theme)
# ---------------------------------------------------------------------------
BG_WHITE = RGBColor(255, 255, 255)     # white background
BG_LIGHT = RGBColor(245, 247, 250)     # very light grey (thank-you slide)
ACCENT = RGBColor(0, 90, 170)          # professional blue
ACCENT2 = RGBColor(0, 140, 90)         # professional green
TEXT_DARK = RGBColor(30, 30, 40)       # near-black for main text
TEXT_BODY = RGBColor(50, 55, 65)       # dark grey for body/bullets
TEXT_MUTED = RGBColor(120, 125, 135)   # muted grey for footers
HIGHLIGHT = RGBColor(0, 90, 170)       # blue highlight


# ---------------------------------------------------------------------------
#  HELPERS
# ---------------------------------------------------------------------------
def _set_slide_bg(slide, color: RGBColor) -> None:
    """Set the background color of a slide."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_textbox(slide, left, top, width, height, text, font_size=18,
                 color=TEXT_DARK, bold=False, alignment=PP_ALIGN.LEFT,
                 font_name="Calibri"):
    """Add a text box to a slide with specified formatting."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def _add_accent_bar(slide, left, top, width, height, color=ACCENT):
    """Add a colored accent bar/rectangle."""
    shape = slide.shapes.add_shape(
        1,  # Rectangle
        left, top, width, height,
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()  # no border
    return shape


def _get_clean_logo_path() -> str:
    """
    Return path to a clean RGB version of the logo (no alpha artifacts).
    Converts RGBA → RGB with white background once, caches the result.
    """
    clean_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "_logo_clean.png"
    )
    if os.path.isfile(clean_path):
        return clean_path
    if not os.path.isfile(SNS_LOGO_PATH):
        return SNS_LOGO_PATH
    try:
        from PIL import Image as PILImage
        logo = PILImage.open(SNS_LOGO_PATH)
        if logo.mode == "RGBA":
            bg = PILImage.new("RGB", logo.size, (255, 255, 255))
            bg.paste(logo, mask=logo.split()[3])  # paste using alpha channel
            bg.save(clean_path)
        else:
            logo.convert("RGB").save(clean_path)
        return clean_path
    except Exception:
        return SNS_LOGO_PATH


def _get_logo_width_for_height(target_height_inches: float) -> float:
    """Calculate logo width in inches for a given height, preserving aspect ratio."""
    try:
        from PIL import Image as PILImage
        logo = PILImage.open(SNS_LOGO_PATH)
        w, h = logo.size
        aspect = w / h
        return target_height_inches * aspect
    except Exception:
        return target_height_inches * 1.43  # fallback ratio


def _add_logo(slide, left=Inches(8.5), top=Inches(6.7), height=Inches(0.65)):
    """Add the SNS Institutions logo to a slide (bottom-right), no border."""
    logo_path = _get_clean_logo_path()
    if os.path.isfile(logo_path):
        try:
            pic = slide.shapes.add_picture(logo_path, left, top, height=height)
            # Remove any border / line around the picture
            pic.line.fill.background()
        except Exception:
            pass  # skip logo if image can't be loaded


def _add_centered_logo(slide, top_inches: float, height_inches: float,
                       slide_width_inches: float = 10.0):
    """Add the logo centered horizontally on the slide."""
    logo_path = _get_clean_logo_path()
    if not os.path.isfile(logo_path):
        return
    try:
        w = _get_logo_width_for_height(height_inches)
        left = (slide_width_inches - w) / 2
        pic = slide.shapes.add_picture(
            logo_path, Inches(left), Inches(top_inches), height=Inches(height_inches),
        )
        pic.line.fill.background()
    except Exception:
        pass


def _set_paragraph_spacing(paragraph, space_before_pt=0, space_after_pt=6,
                            line_spacing_pt=None):
    """Set spacing on a paragraph via XML (python-pptx doesn't expose this directly)."""
    pPr = paragraph._p.get_or_add_pPr()
    spc = pPr.find(qn('a:spcAft'))
    if spc is None:
        spc = pPr.makeelement(qn('a:spcAft'), {})
        pPr.append(spc)
    spc_pts = spc.find(qn('a:spcPts'))
    if spc_pts is None:
        spc_pts = spc.makeelement(qn('a:spcPts'), {})
        spc.append(spc_pts)
    spc_pts.set('val', str(int(space_after_pt * 100)))

    if space_before_pt > 0:
        spc_b = pPr.find(qn('a:spcBef'))
        if spc_b is None:
            spc_b = pPr.makeelement(qn('a:spcBef'), {})
            pPr.append(spc_b)
        spc_b_pts = spc_b.find(qn('a:spcPts'))
        if spc_b_pts is None:
            spc_b_pts = spc_b.makeelement(qn('a:spcPts'), {})
            spc_b.append(spc_b_pts)
        spc_b_pts.set('val', str(int(space_before_pt * 100)))


# ---------------------------------------------------------------------------
#  SLIDE BUILDERS
# ---------------------------------------------------------------------------
def _build_title_slide(prs: Presentation, topic: str, subtitle: str = "") -> None:
    """Create the title slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout
    _set_slide_bg(slide, BG_WHITE)

    # Top accent bar
    _add_accent_bar(slide, Inches(0), Inches(0), Inches(10), Inches(0.08), color=ACCENT)

    # SNS Logo (properly centered, top area)
    _add_centered_logo(slide, top_inches=0.5, height_inches=1.2)

    # Title
    _add_textbox(
        slide, Inches(0.8), Inches(2.0), Inches(8.4), Inches(1.2),
        topic.upper(), font_size=38, color=TEXT_DARK, bold=True,
        alignment=PP_ALIGN.CENTER,
    )

    # Subtitle
    sub = subtitle or "Generated by Mini RAG Prototype"
    _add_textbox(
        slide, Inches(1), Inches(3.4), Inches(8), Inches(0.8),
        sub, font_size=16, color=TEXT_MUTED,
        alignment=PP_ALIGN.CENTER,
    )

    # Bottom accent bar
    _add_accent_bar(
        slide, Inches(3.5), Inches(4.4), Inches(3), Inches(0.05),
        color=ACCENT,
    )

    # Institution name
    _add_textbox(
        slide, Inches(1), Inches(5.0), Inches(8), Inches(0.5),
        "SNS Institutions",
        font_size=20, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER,
    )

    # Footer
    _add_textbox(
        slide, Inches(1), Inches(6.5), Inches(8), Inches(0.5),
        "Powered by Local LLM Prototype | Pure Python RAG Pipeline",
        font_size=11, color=TEXT_MUTED, alignment=PP_ALIGN.CENTER,
    )


def _build_section_slide(prs: Presentation, title: str, body: str,
                         accent_color=ACCENT) -> None:
    """Create a content slide with a title and body text."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(slide, BG_WHITE)

    # Left accent bar
    _add_accent_bar(slide, Inches(0), Inches(0), Inches(0.06), Inches(7.5),
                    color=accent_color)

    # Section title
    _add_textbox(
        slide, Inches(0.8), Inches(0.5), Inches(8.5), Inches(0.8),
        title, font_size=30, color=accent_color, bold=True,
    )

    # Divider line
    _add_accent_bar(
        slide, Inches(0.8), Inches(1.3), Inches(2), Inches(0.04),
        color=accent_color,
    )

    # Body text
    _add_textbox(
        slide, Inches(0.8), Inches(1.7), Inches(8.5), Inches(5),
        body, font_size=18, color=TEXT_BODY,
    )

    # SNS logo
    _add_logo(slide)


def _build_bullet_slide(prs: Presentation, title: str, bullet_text: str,
                         bullet_number: int) -> None:
    """Create a key-point slide with a large number and content."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(slide, BG_WHITE)

    # Large number indicator
    _add_textbox(
        slide, Inches(0.5), Inches(0.5), Inches(1.5), Inches(1.5),
        str(bullet_number), font_size=72, color=ACCENT, bold=True,
    )

    # Vertical accent bar next to number
    _add_accent_bar(
        slide, Inches(1.8), Inches(0.6), Inches(0.05), Inches(1.2),
        color=ACCENT,
    )

    # Title
    _add_textbox(
        slide, Inches(2.2), Inches(0.6), Inches(7), Inches(0.8),
        title, font_size=24, color=TEXT_DARK, bold=True,
    )

    # Content
    _add_textbox(
        slide, Inches(2.2), Inches(1.6), Inches(7), Inches(4.5),
        bullet_text, font_size=18, color=TEXT_BODY,
    )

    # Bottom accent
    _add_accent_bar(
        slide, Inches(0), Inches(7.2), Inches(10), Inches(0.05),
        color=ACCENT2,
    )


def _build_thankyou_slide(prs: Presentation) -> None:
    """Create the closing thank-you slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(slide, BG_LIGHT)

    # SNS Logo (properly centered)
    _add_centered_logo(slide, top_inches=0.8, height_inches=1.2)

    _add_textbox(
        slide, Inches(1), Inches(2.5), Inches(8), Inches(1.5),
        "Thank You!", font_size=48, color=ACCENT, bold=True,
        alignment=PP_ALIGN.CENTER,
    )

    _add_textbox(
        slide, Inches(1), Inches(4.0), Inches(8), Inches(0.6),
        "SNS Institutions",
        font_size=20, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER,
    )

    _add_textbox(
        slide, Inches(1), Inches(4.7), Inches(8), Inches(0.6),
        "Generated by Mini RAG Prototype",
        font_size=14, color=TEXT_MUTED, alignment=PP_ALIGN.CENTER,
    )

    _add_accent_bar(
        slide, Inches(3.5), Inches(5.5), Inches(3), Inches(0.05),
        color=ACCENT,
    )


def _build_content_slide(prs: Presentation, title: str, bullets: list,
                         slide_num: int, accent_color=ACCENT) -> None:
    """Create a content slide with a title and multiple bullet points."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_slide_bg(slide, BG_WHITE)

    # Slide number in top-right corner
    _add_textbox(
        slide, Inches(9.0), Inches(0.15), Inches(0.8), Inches(0.4),
        str(slide_num), font_size=11, color=TEXT_MUTED,
        alignment=PP_ALIGN.RIGHT,
    )

    # Left accent bar
    _add_accent_bar(slide, Inches(0), Inches(0), Inches(0.06), Inches(7.5),
                    color=accent_color)

    # Top accent bar
    _add_accent_bar(slide, Inches(0), Inches(0), Inches(10), Inches(0.06),
                    color=accent_color)

    # Section title
    _add_textbox(
        slide, Inches(0.8), Inches(0.30), Inches(8.5), Inches(0.8),
        title, font_size=26, color=accent_color, bold=True,
    )

    # Divider line under title
    _add_accent_bar(
        slide, Inches(0.8), Inches(1.1), Inches(3.0), Inches(0.04),
        color=accent_color,
    )

    # Bullet points as a multi-paragraph text box with proper spacing
    txBox = slide.shapes.add_textbox(
        Inches(0.8), Inches(1.45), Inches(8.5), Inches(5.2),
    )
    tf = txBox.text_frame
    tf.word_wrap = True

    for idx, bullet in enumerate(bullets):
        if not bullet or not bullet.strip():
            continue
        if idx == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()

        # Use run-level formatting for reliable rendering
        run = p.add_run()
        run.text = chr(9679) + "   " + bullet.strip()  # ● bullet char
        run.font.size = Pt(14)
        run.font.color.rgb = TEXT_BODY
        run.font.name = "Calibri"
        p.alignment = PP_ALIGN.LEFT

        # Add spacing between bullet points
        _set_paragraph_spacing(p, space_before_pt=4, space_after_pt=10)

    # SNS logo (bottom-right)
    _add_logo(slide)

    # Bottom accent bar
    _add_accent_bar(
        slide, Inches(0), Inches(7.2), Inches(10), Inches(0.05),
        color=ACCENT2,
    )


# ---------------------------------------------------------------------------
#  SCRIPT PARSER
# ---------------------------------------------------------------------------
def parse_lecture_script(script: str) -> dict:
    """
    Parse the structured lecture script into sections.

    Returns dict with keys:
        topic, keywords, introduction,
        key_points (list of dicts with 'title', 'body', 'bullets'),
        conclusion
    """
    result = {
        "topic": "Lecture",
        "keywords": "",
        "introduction": "",
        "key_points": [],
        "conclusion": "",
    }

    # Extract topic
    topic_match = re.search(r"Topic:\s*(.+)", script)
    if topic_match:
        result["topic"] = topic_match.group(1).strip()

    # Extract keywords
    kw_match = re.search(r"Key Concepts:\s*(.+)", script)
    if kw_match:
        result["keywords"] = kw_match.group(1).strip()

    # Separators can be \u2500 (box-drawing) or regular hyphens/equals
    SEP = r"[-=\u2500]"

    # Extract introduction
    intro_match = re.search(
        r"INTRODUCTION\s*" + SEP + r"+\s*\n(.*?)\n\s*" + SEP + r"*\s*KEY POINTS",
        script, re.DOTALL,
    )
    if not intro_match:
        intro_match = re.search(
            r"INTRODUCTION\s*\n(.*?)KEY POINTS",
            script, re.DOTALL,
        )
    if intro_match:
        result["introduction"] = intro_match.group(1).strip()

    # Extract key points section
    kp_match = re.search(
        r"KEY POINTS\s*" + SEP + r"+\s*\n(.*?)\n\s*" + SEP + r"*\s*CONCLUSION",
        script, re.DOTALL,
    )
    if not kp_match:
        kp_match = re.search(
            r"KEY POINTS\s*\n(.*?)CONCLUSION",
            script, re.DOTALL,
        )
    if kp_match:
        raw_points = kp_match.group(1).strip()

        # Try new format: * Title\n    body\n    - sub-bullet
        point_blocks = re.split(r"\n\s*\*\s+", "\n" + raw_points)
        parsed_points = []
        for block in point_blocks:
            block = block.strip()
            if not block or len(block) < 10:
                continue
            lines = block.split("\n")
            title = lines[0].strip()
            body_parts = []
            bullets = []
            for line in lines[1:]:
                stripped = line.strip()
                if stripped.startswith("- "):
                    bullets.append(stripped[2:].strip())
                elif stripped:
                    body_parts.append(stripped)
            parsed_points.append({
                "title": title,
                "body": " ".join(body_parts),
                "bullets": bullets,
            })

        if parsed_points:
            result["key_points"] = parsed_points
        else:
            # Fallback: old bullet format with \u2022 or *
            old_bullets = re.split(r"[\u2022*]\s*", raw_points)
            for b in old_bullets:
                b = b.strip()
                if len(b) > 10:
                    result["key_points"].append({
                        "title": f"Key Point {len(result['key_points']) + 1}",
                        "body": b,
                        "bullets": [b],
                    })

    # Extract conclusion
    conc_match = re.search(
        r"CONCLUSION\s*" + SEP + r"+\s*\n(.*?)(?:\s*=+\s*$|\Z)",
        script, re.DOTALL,
    )
    if not conc_match:
        conc_match = re.search(
            r"CONCLUSION\s*\n(.*?)(?:\s*=+\s*$|\Z)",
            script, re.DOTALL,
        )
    if conc_match:
        result["conclusion"] = conc_match.group(1).strip()

    # Fallback: if parsing completely failed
    if not result["introduction"] and not result["key_points"]:
        lines = [l.strip() for l in script.split("\n") if len(l.strip()) > 20]
        if lines:
            result["introduction"] = lines[0]
            for i, line in enumerate(lines[1:min(7, len(lines))]):
                result["key_points"].append({
                    "title": f"Key Point {i + 1}",
                    "body": line,
                    "bullets": [line],
                })
            if len(lines) > 7:
                result["conclusion"] = lines[-1]

    return result


# ---------------------------------------------------------------------------
#  MAIN: generate_ppt()
# ---------------------------------------------------------------------------
def generate_ppt(script: str, output_path: str) -> str:
    """
    Generate a 10-slide PowerPoint presentation from a lecture script.

    Slide layout:
        1  - Title slide
        2  - Introduction & Overview
        3–8 - Key-point content slides (6 slides with bullet points)
        9  - Conclusion & Summary
        10 - Thank You

    Args:
        script: the structured lecture text (from local_llm)
        output_path: where to save the .pptx file

    Returns: path to the saved .pptx file
    """
    print("  [PPT] Parsing lecture script ...")
    sections = parse_lecture_script(script)

    prs = Presentation()
    # Set slide size to widescreen 16:9
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    topic = sections["topic"]
    print(f"  [PPT] Topic: {topic}")

    slide_num = 1

    # ---- Slide 1: Title slide ----
    subtitle = f"Key Concepts: {sections['keywords']}" if sections['keywords'] else ""
    _build_title_slide(prs, topic, subtitle)
    slide_num += 1

    # ---- Slide 2: Introduction & Overview ----
    if sections["introduction"]:
        intro_lines = [l.strip() for l in sections["introduction"].split("\n") if l.strip()]
        if not intro_lines:
            intro_lines = [sections["introduction"]]
        _build_content_slide(prs, "Introduction & Overview", intro_lines, slide_num)
    else:
        _build_content_slide(
            prs, "Introduction & Overview",
            [f"Welcome to this presentation on {topic}.",
             "We will explore the key concepts, principles, and applications.",
             "Each section builds on the foundations of the previous one.",
             "Let us begin our exploration of the topic."],
            slide_num,
        )
    slide_num += 1

    # ---- Slides 3–8: Key-point content slides ----
    accent_colors = [ACCENT, ACCENT2, ACCENT, ACCENT2, ACCENT, ACCENT2]
    key_points = sections["key_points"]

    for i, point in enumerate(key_points):
        if isinstance(point, dict):
            title = point.get("title", f"Key Point {i + 1}")
            body = point.get("body", "")
            bullets = point.get("bullets", [])
            slide_bullets = []
            if body:
                slide_bullets.append(body)
            slide_bullets.extend(bullets)
        else:
            title = f"Key Point {i + 1}"
            slide_bullets = [str(point)]

        if not slide_bullets:
            slide_bullets = [f"Important aspect of {topic}."]

        color = accent_colors[i % len(accent_colors)]
        _build_content_slide(prs, title, slide_bullets, slide_num, accent_color=color)
        slide_num += 1

    # Pad to ensure we have at least 6 content slides (slides 3–8)
    while slide_num < 9:
        pad_idx = slide_num - 3
        _build_content_slide(
            prs, f"Additional Insights on {topic}",
            [f"Further exploration of {topic} reveals additional insights.",
             "Consider the interconnections between the concepts discussed.",
             "Each aspect builds upon the foundations established earlier.",
             "Continued study will deepen understanding of these themes.",
             "The practical implications are significant and far-reaching."],
            slide_num,
            accent_color=accent_colors[pad_idx % len(accent_colors)],
        )
        slide_num += 1

    # ---- Slide 9: Conclusion & Summary ----
    if sections["conclusion"]:
        conc_lines = [l.strip() for l in sections["conclusion"].split("\n") if l.strip()]
        if not conc_lines:
            conc_lines = [sections["conclusion"]]
        _build_content_slide(prs, "Conclusion & Summary", conc_lines, slide_num,
                             accent_color=ACCENT2)
    else:
        _build_content_slide(
            prs, "Conclusion & Summary",
            [f"We have explored the key aspects of {topic}.",
             "The concepts discussed form a comprehensive framework.",
             "Further reading is recommended for deeper understanding.",
             "Thank you for your attention to this material."],
            slide_num, accent_color=ACCENT2,
        )
    slide_num += 1

    # ---- Slide 10: Thank You ----
    _build_thankyou_slide(prs)

    # Save
    prs.save(output_path)
    slide_count = len(prs.slides)
    print(f"  [PPT] Saved {slide_count} slides to '{output_path}'")
    return output_path


# ---------------------------------------------------------------------------
#  SLIDE IMAGE HELPERS  (used by app.py for video generation)
# ---------------------------------------------------------------------------
def pptx_to_slide_images(pptx_path: str, width: int = 1280,
                         height: int = 720) -> list[str]:
    """
    Try to convert a .pptx file to slide images using PowerPoint COM automation.
    Returns a list of image file paths, or an empty list if COM is unavailable.
    """
    try:
        import comtypes.client  # type: ignore
        import pythoncom        # type: ignore
    except ImportError:
        return []

    try:
        pythoncom.CoInitialize()
        pp = comtypes.client.CreateObject("PowerPoint.Application")
        pp.Visible = 1
        pptx_abs = os.path.abspath(pptx_path)
        deck = pp.Presentations.Open(pptx_abs, WithWindow=False)

        out_dir = os.path.join(os.path.dirname(pptx_abs), "slide_images")
        os.makedirs(out_dir, exist_ok=True)
        deck.SaveAs(out_dir, 17)  # 17 = ppSaveAsPNG
        deck.Close()
        pp.Quit()

        images = sorted(
            [os.path.join(out_dir, f) for f in os.listdir(out_dir)
             if f.lower().endswith((".png", ".jpg"))],
        )
        return images
    except Exception:
        return []


def render_slide_images(script: str, width: int = 1280,
                        height: int = 720) -> list[str]:
    """
    Render simple slide images from a lecture script using Pillow.
    Returns a list of temporary image file paths.

    This is a fallback when PowerPoint COM automation is not available.
    """
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
    except ImportError:
        return []

    sections = parse_lecture_script(script)
    slides_data = []

    # Title slide
    slides_data.append({"title": sections["topic"], "bullets": []})

    # Introduction
    if sections["introduction"]:
        intro_lines = [l.strip() for l in sections["introduction"].split("\n") if l.strip()]
        slides_data.append({"title": "Introduction & Overview", "bullets": intro_lines[:5]})

    # Key points
    for point in sections["key_points"]:
        if isinstance(point, dict):
            title = point.get("title", "Key Point")
            bullets = point.get("bullets", [])
            if point.get("body"):
                bullets = [point["body"]] + bullets
        else:
            title = "Key Point"
            bullets = [str(point)]
        slides_data.append({"title": title, "bullets": bullets[:5]})

    # Conclusion
    if sections["conclusion"]:
        conc_lines = [l.strip() for l in sections["conclusion"].split("\n") if l.strip()]
        slides_data.append({"title": "Conclusion & Summary", "bullets": conc_lines[:5]})

    # Thank you
    slides_data.append({"title": "Thank You!", "bullets": []})

    # Render each slide as a PNG
    out_dir = os.path.join("output", "slide_images")
    os.makedirs(out_dir, exist_ok=True)

    try:
        font_title = ImageFont.truetype("arial.ttf", 36)
        font_body = ImageFont.truetype("arial.ttf", 22)
    except (OSError, IOError):
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()

    images = []
    for idx, sd in enumerate(slides_data):
        img = Image.new("RGB", (width, height), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)

        # Left accent bar
        draw.rectangle([(0, 0), (5, height)], fill=(0, 90, 170))
        # Top accent bar
        draw.rectangle([(0, 0), (width, 5)], fill=(0, 90, 170))

        # Title
        draw.text((60, 25), sd["title"], fill=(0, 90, 170), font=font_title)
        # Divider
        draw.line([(60, 72), (400, 72)], fill=(0, 90, 170), width=3)

        # Bullets
        y = 95
        for bullet in sd["bullets"][:6]:
            text = f"●   {bullet}"
            # Wrap long lines
            if len(text) > 95:
                text = text[:92] + "..."
            draw.text((70, y), text, fill=(50, 55, 65), font=font_body)
            y += 42

        # Bottom accent bar
        draw.rectangle([(0, height - 5), (width, height)], fill=(0, 140, 90))

        path = os.path.join(out_dir, f"slide_{idx + 1:02d}.png")
        img.save(path)
        images.append(path)

    return images
