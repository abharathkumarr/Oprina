"""
Builds a PDF version of the CMPE 295B first-draft report directly with
reportlab, reusing the exact same content (CHAPTERS, GLOSSARY, REFERENCES,
etc.) defined in _build_project_report.py, so the .docx and .pdf always stay
in sync without relying on any GUI app (Word/LibreOffice) for conversion.

Usage:
    python3 docs/_build_project_report_pdf.py

Output:
    docs/Oprina_Project_Report_Draft1.pdf
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from _build_project_report import (  # noqa: E402
    CHAPTERS, GLOSSARY, REFERENCES, APPENDIX_TEXT, APPENDIX_CODE,
    APPENDIX_CODE_ENV, APPENDIX_TEXT_2, APPENDIX_TEXT_3,
    TITLE, AUTHORS, ABSTRACT_TEXT, ACK_TEXT, IMG_DIR,
)

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle,
)
from reportlab.lib import colors

try:
    from PIL import Image as PILImage
except ImportError:
    PILImage = None

OUT_PATH = os.path.join(os.path.dirname(__file__), "Oprina_Project_Report_Draft1.pdf")

# Matches MAX_IMG_WIDTH_IN / MAX_IMG_HEIGHT_IN in _build_project_report.py
# (the real .docx's usable text width given its 1.5in/1.0in margins), so
# this reference PDF's page-count estimate for image-heavy pages matches
# the real document instead of using an arbitrary fixed 5x3.1in box.
MAX_IMG_WIDTH_IN = 6.0
MAX_IMG_HEIGHT_IN = 6.2


def fit_image_box_pt(path, max_w_in, max_h_in):
    """Same proportional-fit logic as fit_image_box() in
    _build_project_report.py, returning reportlab point values."""
    if PILImage is None:
        return max_w_in * inch, max_h_in * inch
    with PILImage.open(path) as im:
        px_w, px_h = im.size
    aspect = px_h / px_w
    width_in = max_w_in
    height_in = width_in * aspect
    if height_in > max_h_in:
        height_in = max_h_in
        width_in = height_in / aspect
    return width_in * inch, height_in * inch

styles = getSampleStyleSheet()
# NOTE ON PAGE-NUMBER FIDELITY: the real .docx's "Normal" style (which every
# body paragraph AND every heading style inherits from, since none of them
# override it) is Times New Roman 12pt with an EXACT 28pt line height
# (<w:spacing w:line="560" w:lineRule="exact"/>), and the real section margins
# are left=1.5in, right=1.0in, top=1.3in, bottom=1.0in. This reference PDF is
# the page-number oracle for the DOCX's baked-in TOC/LOF/LOT, so it must match
# those metrics as closely as reportlab allows, or the estimated page numbers
# drift further and further from Word's real pagination as content
# accumulates (confirmed bug: previous Helvetica-ish ~10pt/14pt-leading/
# 1in-margin settings produced numbers already off by 3-5 pages within the
# first two chapters). This is still an approximation of Word's real layout
# engine (hyphenation, kerning, and exact font metrics differ), not a
# byte-identical guarantee; the DOCX's TOC is also a live Word field that
# self-corrects to the true page numbers when opened in real Microsoft Word
# and recalculated (Ctrl+A, then F9, or via Print Preview).
styles.add(ParagraphStyle(name="TitlePage", parent=styles["Title"], fontName="Times-Bold", fontSize=20, spaceAfter=18, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="CenteredBody", parent=styles["Normal"], fontName="Times-Roman", fontSize=12, leading=28, alignment=TA_CENTER, spaceAfter=0))
styles.add(ParagraphStyle(name="SectionHeading1", parent=styles["Heading1"], fontName="Times-Bold", fontSize=14, leading=28, spaceBefore=0, spaceAfter=0))
styles.add(ParagraphStyle(name="SectionHeading2", parent=styles["Heading2"], fontName="Times-Bold", fontSize=12, leading=28, spaceBefore=4, spaceAfter=0))
styles.add(ParagraphStyle(name="SectionHeading3", parent=styles["Heading3"], fontName="Times-BoldItalic", fontSize=12, leading=28, spaceBefore=4, spaceAfter=0))
styles.add(ParagraphStyle(name="BodyJustified", parent=styles["BodyText"], fontName="Times-Roman", fontSize=12, alignment=TA_JUSTIFY, spaceAfter=4, leading=28))
styles.add(ParagraphStyle(name="FigCaption", parent=styles["Italic"], fontName="Times-Italic", fontSize=12, alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name="GlossTerm", parent=styles["BodyText"], fontName="Times-Roman", fontSize=12, spaceAfter=4, leading=28))
styles.add(ParagraphStyle(name="RefEntry", parent=styles["BodyText"], fontName="Times-Roman", fontSize=12, spaceAfter=4, leading=28, leftIndent=18, firstLineIndent=-18))


def esc(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def build():
    doc = SimpleDocTemplate(
        OUT_PATH, pagesize=letter,
        # Matches the real .docx section margins exactly (left=1.5in is not
        # a typo: the real template's left margin is wider than the right,
        # to leave room for binding).
        leftMargin=1.5 * inch, rightMargin=1.0 * inch,
        topMargin=1.3 * inch, bottomMargin=1.0 * inch,
    )
    story = []

    # ---------------- Title page ----------------
    story.append(Spacer(1, 1.5 * inch))
    story.append(Paragraph(esc(TITLE), styles["TitlePage"]))
    story.append(Spacer(1, 0.3 * inch))
    for line in [
        "A Project Report", "Presented to",
        "The Faculty of the College of Engineering", "San Jose State University",
        "In Partial Fulfillment", "Of the Requirements for the Degree",
        "Master of Science in Software Engineering",
    ]:
        story.append(Paragraph(line, styles["CenteredBody"]))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("By", styles["CenteredBody"]))
    story.append(Paragraph(esc(AUTHORS), styles["CenteredBody"]))
    story.append(Paragraph("December 2026", styles["CenteredBody"]))
    story.append(PageBreak())

    # ---------------- Copyright ----------------
    story.append(Spacer(1, 2.5 * inch))
    story.append(Paragraph("Copyright \u00a9 2026", styles["CenteredBody"]))
    story.append(Paragraph(esc(AUTHORS), styles["CenteredBody"]))
    story.append(Paragraph("ALL RIGHTS RESERVED", styles["CenteredBody"]))
    story.append(PageBreak())

    # ---------------- Approval ----------------
    # Canvas's "Submit Final Project Report (Group)" assignment explicitly
    # requires the PDF to include "only your advisor's signature" -- trimmed
    # to Andrew Bond alone rather than the full three-signature university
    # thesis template. A real signature still needs to be collected from him
    # before this PDF is submitted; this only fixes the page layout.
    story.append(Paragraph("APPROVED", styles["SectionHeading1"]))
    for line in [
        "Andrew Bond, Project Advisor",
    ]:
        story.append(Spacer(1, 0.4 * inch))
        story.append(Paragraph("_____________________________", styles["Normal"]))
        story.append(Paragraph(line, styles["Normal"]))
    story.append(PageBreak())

    # ---------------- Abstract ----------------
    story.append(Paragraph("ABSTRACT", styles["SectionHeading1"]))
    story.append(Paragraph(esc(TITLE), styles["CenteredBody"]))
    story.append(Paragraph(f"By {esc(AUTHORS)}", styles["CenteredBody"]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(esc(ABSTRACT_TEXT), styles["BodyJustified"]))
    story.append(PageBreak())

    # ---------------- Acknowledgments ----------------
    story.append(Paragraph("Acknowledgments", styles["SectionHeading1"]))
    story.append(Paragraph(esc(ACK_TEXT), styles["BodyJustified"]))
    story.append(PageBreak())

    # ---------------- Table of Contents (text list, not a live field) ----------------
    story.append(Paragraph("Table of Contents", styles["SectionHeading1"]))
    for chap_title, sections in CHAPTERS:
        story.append(Paragraph(esc(chap_title), styles["SectionHeading2"]))
        for sec_title, level, _items in sections:
            if level in (2, 3):
                indent = "&nbsp;&nbsp;&nbsp;&nbsp;" if level == 3 else ""
                story.append(Paragraph(f"{indent}{esc(sec_title)}", styles["Normal"]))
    story.append(Paragraph("Glossary", styles["Normal"]))
    story.append(Paragraph("References", styles["Normal"]))
    story.append(Paragraph("Appendices", styles["Normal"]))
    story.append(PageBreak())

    # ---------------- List of Figures / List of Tables ----------------
    fig_captions = []
    table_captions = []
    for _chap_title, _sections in CHAPTERS:
        for sec_title, level, items in _sections:
            if level == 5:
                for item in items:
                    if isinstance(item, tuple) and item[0] == "img":
                        fig_captions.append(item[2])
            elif level == 4:
                table_captions.append(sec_title)

    story.append(Paragraph("List of Figures", styles["SectionHeading1"]))
    for cap in fig_captions:
        story.append(Paragraph(esc(cap), styles["Normal"]))
    story.append(PageBreak())

    story.append(Paragraph("List of Tables", styles["SectionHeading1"]))
    for cap in table_captions:
        story.append(Paragraph(esc(cap), styles["Normal"]))
    story.append(PageBreak())

    # ---------------- Chapters ----------------
    fig_num = 0
    for chap_title, sections in CHAPTERS:
        story.append(Paragraph(esc(chap_title), styles["SectionHeading1"]))
        for sec_title, level, items in sections:
            if level in (2, 3):
                style = styles["SectionHeading2"] if level == 2 else styles["SectionHeading3"]
                if sec_title.strip():
                    story.append(Paragraph(esc(sec_title), style))
                for item in items:
                    if isinstance(item, str):
                        for para in item.split("\n\n"):
                            para = para.strip()
                            if para:
                                story.append(Paragraph(esc(para), styles["BodyJustified"]))
            elif level == 4:
                story.append(Paragraph(esc(sec_title), styles["FigCaption"]))
                for item in items:
                    if isinstance(item, tuple) and item[0] == "table":
                        rows = item[1]
                        t = Table(rows, hAlign="CENTER", colWidths=None)
                        t.setStyle(TableStyle([
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2d2d2d")),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
                            ("TOPPADDING", (0, 0), (-1, -1), 4),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                        ]))
                        story.append(t)
                        story.append(Spacer(1, 10))
            elif level == 99:
                for item in items:
                    if isinstance(item, str):
                        for para in item.split("\n\n"):
                            para = para.strip()
                            if para:
                                story.append(Paragraph(esc(para), styles["BodyJustified"]))
            elif level == 5:
                for item in items:
                    if isinstance(item, tuple) and item[0] == "img":
                        _, fname, caption = item
                        path = os.path.join(IMG_DIR, fname)
                        if os.path.exists(path):
                            try:
                                w_pt, h_pt = fit_image_box_pt(path, MAX_IMG_WIDTH_IN, MAX_IMG_HEIGHT_IN)
                                img = Image(path, width=w_pt, height=h_pt)
                                img.hAlign = "CENTER"
                                story.append(img)
                            except Exception:
                                pass
                        story.append(Paragraph(esc(caption), styles["FigCaption"]))
                    elif isinstance(item, str):
                        for para in item.split("\n\n"):
                            para = para.strip()
                            if para:
                                story.append(Paragraph(esc(para), styles["BodyJustified"]))
        story.append(PageBreak())

    # ---------------- Glossary ----------------
    story.append(Paragraph("Glossary", styles["SectionHeading1"]))
    for term, definition in GLOSSARY:
        story.append(Paragraph(f"<b>{esc(term)}:</b> {esc(definition)}", styles["GlossTerm"]))
    story.append(PageBreak())

    # ---------------- References ----------------
    story.append(Paragraph("References", styles["SectionHeading1"]))
    for ref in REFERENCES:
        story.append(Paragraph(esc(ref), styles["RefEntry"]))
    story.append(PageBreak())

    # ---------------- Appendices ----------------
    story.append(Paragraph("Appendices", styles["SectionHeading1"]))
    code_style = ParagraphStyle(name="Code", parent=styles["Code"], fontSize=9, backColor=colors.HexColor("#f5f5f5"))
    for t in APPENDIX_TEXT:
        story.append(Paragraph(esc(t), styles["BodyJustified"]))
    for c in APPENDIX_CODE_ENV:
        story.append(Paragraph(esc(c), code_style))
    for t in APPENDIX_TEXT_2:
        story.append(Paragraph(esc(t), styles["BodyJustified"]))
    for c in APPENDIX_CODE:
        story.append(Paragraph(esc(c), code_style))
    for t in APPENDIX_TEXT_3:
        story.append(Paragraph(esc(t), styles["BodyJustified"]))

    doc.build(story)
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    build()
