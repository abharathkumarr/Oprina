from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu


DOCS = Path(__file__).resolve().parent
IMAGES = DOCS / "images"
OUT = DOCS / "Workbook2_Presentation_Final.pptx"

# Clean academic palette (no purple / neon)
INK = RGBColor(28, 35, 43)
MUTED = RGBColor(80, 90, 100)
ACCENT = RGBColor(27, 94, 110)  # deep teal
ACCENT_SOFT = RGBColor(232, 242, 244)
PANEL = RGBColor(248, 249, 250)
WHITE = RGBColor(255, 255, 255)
RULE = RGBColor(210, 216, 220)


def set_run(p, text, size=18, bold=False, color=INK, font="Calibri"):
    p.clear()
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    return run


def add_bg(slide, prs):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.fill.background()


def add_left_rail(slide, prs):
    rail = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.18), prs.slide_height
    )
    rail.fill.solid()
    rail.fill.fore_color.rgb = ACCENT
    rail.line.fill.background()


def add_header(slide, eyebrow, title):
    # eyebrow
    box = slide.shapes.add_textbox(Inches(0.55), Inches(0.28), Inches(12.2), Inches(0.28))
    tf = box.text_frame
    tf.word_wrap = False
    set_run(tf.paragraphs[0], eyebrow.upper(), size=11, bold=True, color=ACCENT)

    # title
    box = slide.shapes.add_textbox(Inches(0.55), Inches(0.52), Inches(12.2), Inches(0.55))
    tf = box.text_frame
    tf.word_wrap = True
    set_run(tf.paragraphs[0], title, size=26, bold=True, color=INK)

    # thin rule under header
    rule = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.12), Inches(12.2), Inches(0.025)
    )
    rule.fill.solid()
    rule.fill.fore_color.rgb = RULE
    rule.line.fill.background()


def add_footer(slide, n, total=5):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(8.0), Inches(0.28))
    tf = box.text_frame
    set_run(tf.paragraphs[0], "CMPE 295A · Workbook 2", size=10, color=MUTED)

    box = slide.shapes.add_textbox(Inches(10.5), Inches(7.05), Inches(2.3), Inches(0.28))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    set_run(p, f"{n} / {total}", size=10, bold=True, color=MUTED)


def add_panel(slide, left, top, width, height):
    panel = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.color.rgb = RULE
    panel.line.width = Pt(1)
    try:
        panel.adjustments[0] = 0.05
    except Exception:
        pass
    return panel


def add_bullets(slide, bullets, left, top, width, height, font_size=16):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    first = True
    for bullet in bullets:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        set_run(p, "•  " + bullet, size=font_size, color=INK)
        p.space_after = Pt(10)
        p.line_spacing = 1.15


def add_image(slide, path, left, top, width=None, height=None):
    kwargs = {}
    if width is not None:
        kwargs["width"] = Inches(width)
    if height is not None:
        kwargs["height"] = Inches(height)
    return slide.shapes.add_picture(str(path), Inches(left), Inches(top), **kwargs)


def add_metric_card(slide, left, top, width, height, label, value, note):
    add_panel(slide, left, top, width, height)
    box = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.15), Inches(width - 0.36), Inches(1.5))
    tf = box.text_frame
    tf.word_wrap = True
    set_run(tf.paragraphs[0], label, size=11, bold=True, color=ACCENT)
    p = tf.add_paragraph()
    set_run(p, value, size=22, bold=True, color=INK)
    p.space_before = Pt(4)
    p = tf.add_paragraph()
    set_run(p, note, size=12, color=MUTED)
    p.space_before = Pt(4)


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

# ---------- Slide 1 ----------
slide = prs.slides.add_slide(blank)
add_bg(slide, prs)
add_left_rail(slide, prs)
add_header(slide, "Workbook 2 · Project Overview", "Oprina: Voice-Enabled AI Assistant")
add_panel(slide, 0.55, 1.4, 4.9, 5.2)
add_bullets(
    slide,
    [
        "Multi-agent assistant for Gmail and Google Calendar",
        "React frontend, FastAPI backend, Supabase, Google ADK, Vertex AI",
        "Voice in → tool execution → spoken response + avatar",
        "Workbook 2 focus: implementation evidence, evaluation, progress",
    ],
    left=0.8,
    top=1.7,
    width=4.4,
    height=4.6,
    font_size=16,
)
add_image(slide, IMAGES / "Oprina_Architecture_Diagram.drawio.png", left=5.7, top=1.4, width=7.0)
add_footer(slide, 1)

# ---------- Slide 2 ----------
slide = prs.slides.add_slide(blank)
add_bg(slide, prs)
add_left_rail(slide, prs)
add_header(slide, "System Design", "Live Prototype Architecture")
add_panel(slide, 0.55, 1.4, 4.7, 5.2)
add_bullets(
    slide,
    [
        "Root agent routes to email and calendar sub-agents",
        "Email agent: 34 Gmail tools · Calendar agent: 4 tools",
        "STT, TTS, OAuth, and avatar services integrated",
        "Verified end-to-end prototype: input → routing → Gmail send",
    ],
    left=0.8,
    top=1.7,
    width=4.2,
    height=4.6,
    font_size=16,
)
add_image(slide, IMAGES / "wb2_fig3_avatar_loaded_dashboard.png", left=5.5, top=1.45, width=7.2)
add_footer(slide, 2)

# ---------- Slide 3 ----------
slide = prs.slides.add_slide(blank)
add_bg(slide, prs)
add_left_rail(slide, prs)
add_header(slide, "Evaluation Methodology", "Setup and Baselines")
add_panel(slide, 0.55, 1.4, 4.7, 5.2)
add_bullets(
    slide,
    [
        "Same 8-case email workflow dataset for all systems",
        "Oprina: full multi-agent assistant",
        "Baseline A: rule-based keyword matcher",
        "Baseline B: single-agent Gemini function calling",
        "Metrics: tool selection, argument accuracy, latency",
    ],
    left=0.8,
    top=1.65,
    width=4.2,
    height=4.7,
    font_size=15,
)
add_image(slide, IMAGES / "wb2_fig1_confirm_before_send.png", left=5.5, top=1.4, width=7.15)
add_footer(slide, 3)

# ---------- Slide 4 ----------
slide = prs.slides.add_slide(blank)
add_bg(slide, prs)
add_left_rail(slide, prs)
add_header(slide, "Results", "Evaluation Outcomes")

add_metric_card(
    slide, 0.55, 1.4, 4.0, 1.55,
    "Baseline A", "50% on 8 cases", "100% on original 4; drops when intents overlap",
)
add_metric_card(
    slide, 0.55, 3.15, 4.0, 1.55,
    "Baseline B", "50% functional", "Limited to 4 declared tools",
)
add_metric_card(
    slide, 0.55, 4.9, 4.0, 1.55,
    "Oprina", "75% tool-match", "100% coverage · live Gmail send verified",
)

add_image(slide, IMAGES / "wb2_evaluation_accuracy.png", left=4.85, top=1.35, width=4.0)
add_image(slide, IMAGES / "wb2_evaluation_latency.png", left=9.0, top=1.35, width=3.8)
add_footer(slide, 4)

# ---------- Slide 5 ----------
slide = prs.slides.add_slide(blank)
add_bg(slide, prs)
add_left_rail(slide, prs)
add_header(slide, "Progress & Plan", "Semester A Progress · Semester B Roadmap")
add_panel(slide, 0.55, 1.4, 4.5, 5.2)
add_bullets(
    slide,
    [
        "Completed: baselines, live comparison, RLS, OAuth, voice/avatar verification",
        "First live end-to-end prototype earlier than planned for Semester A",
        "Semester B: extend evaluation, harden deployment, user study, final report",
    ],
    left=0.8,
    top=1.75,
    width=4.0,
    height=4.5,
    font_size=15,
)
add_image(slide, IMAGES / "wb2_gantt_semester_b.png", left=5.3, top=1.4, width=7.4)
add_footer(slide, 5)

prs.save(OUT)
print(OUT)
