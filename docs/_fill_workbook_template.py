"""
Fills the official SJSU Workbook 2 template (TEMPLATE below) with the
chapter content drafted in Workbook2_Draft_Sections.md, producing
Workbook2_Template_Filled.docx.

It parses the markdown file's "## Chapter N: ..." headings into sections,
then walks the template docx and inserts each section's content under the
matching heading, so the output keeps the template's official styles
(fonts, numbering, margins) rather than the plain markdown formatting.

NOTE: TEMPLATE below is a hardcoded local path to wherever the official
template docx was downloaded on this machine. If you're re-running this on
a different machine, update that path first (the file itself is not part
of this repo, since it's SJSU's own template, not project content).

Usage:
    python3 docs/_fill_workbook_template.py
"""

from copy import deepcopy
from pathlib import Path
import re

from docx import Document
from docx.shared import Inches
from docx.text.paragraph import Paragraph


ROOT = Path(__file__).resolve().parent
SRC_MD = ROOT / "Workbook2_Draft_Sections.md"
TEMPLATE = Path("/Users/hahaharshi/Downloads/Project Workbook Template - research v2 (1).docx")
OUT = ROOT / "Workbook2_Template_Filled.docx"


def markdown_sections(text):
    matches = list(re.finditer(r"^## (Chapter \d+: .+)$", text, flags=re.M))
    sections = {}
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        title = m.group(1)
        body = text[start:end].strip()
        sections[title] = body
    return sections


def insert_paragraph_after(paragraph, text="", style=None):
    new_p = deepcopy(paragraph._p)
    new_p.clear_content()
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if text:
        new_para.add_run(text)
    if style:
        try:
            new_para.style = style
        except KeyError:
            new_para.style = "Normal"
    return new_para


def add_table_after(paragraph, rows):
    tbl = paragraph._parent.add_table(rows=1, cols=len(rows[0]), width=Inches(6.5))
    try:
        tbl.style = "Table Grid"
    except KeyError:
        pass
    hdr = tbl.rows[0].cells
    for i, cell in enumerate(rows[0]):
        hdr[i].text = cell
    for row in rows[1:]:
        cells = tbl.add_row().cells
        for i, cell in enumerate(row):
            cells[i].text = cell
    paragraph._p.addnext(tbl._tbl)
    return tbl


def parse_markdown_into_doc(anchor_para, text):
    lines = text.splitlines()
    current = anchor_para
    i = 0
    in_code = False

    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if stripped.startswith("## "):
            i += 1
            continue

        if stripped.startswith("<div style=\"page-break-before"):
            current = insert_paragraph_after(current)
            current.add_run().add_break()
            i += 1
            continue

        if stripped.startswith("<img src="):
            m = re.search(r'src="([^"]+)"', stripped)
            if m:
                img_path = ROOT / m.group(1)
                current = insert_paragraph_after(current)
                run = current.add_run()
                run.add_picture(str(img_path), width=Inches(5.7))
            i += 1
            continue

        if stripped.startswith("!["):
            m = re.search(r"\]\(([^)]+)\)", stripped)
            if m:
                img_path = ROOT / m.group(1)
                current = insert_paragraph_after(current)
                run = current.add_run()
                run.add_picture(str(img_path), width=Inches(5.7))
            i += 1
            continue

        if stripped.startswith("```"):
            in_code = not in_code
            if in_code:
                current = insert_paragraph_after(current, style="No Spacing")
            i += 1
            continue

        if in_code:
            current = insert_paragraph_after(current, line, style="No Spacing")
            i += 1
            continue

        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(row)
                i += 1
            if len(rows) >= 2 and all(set(r.replace("-", "").strip()) == set() for r in rows[1]):
                rows.pop(1)
            current = insert_paragraph_after(current)
            add_table_after(current, rows)
            continue

        if stripped.startswith("### "):
            current = insert_paragraph_after(current, stripped[4:], style="Heading 2")
            i += 1
            continue

        if stripped.startswith("#### "):
            current = insert_paragraph_after(current, stripped[5:], style="Heading 3")
            i += 1
            continue

        if stripped.startswith("- "):
            current = insert_paragraph_after(current, stripped[2:], style="List Bullet")
            i += 1
            continue

        if re.match(r"^\d+\.\s", stripped):
            text_val = re.sub(r"^\d+\.\s", "", stripped)
            current = insert_paragraph_after(current, text_val, style="List Number")
            i += 1
            continue

        if stripped == "":
            i += 1
            continue

        current = insert_paragraph_after(current, stripped, style="Normal")
        i += 1


md_text = SRC_MD.read_text(encoding="utf-8")
sections = markdown_sections(md_text)

doc = Document(str(TEMPLATE))

heading_map = {
    "Evaluation Methodology": "Chapter 6: Evaluation Methodology",
    "System Design/Methodology": "Chapter 7: System Design / Methodology",
    "Implementation Plan and Progress": "Chapter 8: Implementation Plan and Progress",
    "Project Schedule": "Chapter 9: Project Schedule",
}

for p in doc.paragraphs:
    txt = p.text.strip()
    if txt in heading_map:
        parse_markdown_into_doc(p, sections[heading_map[txt]])

removals = []
for p in doc.paragraphs:
    txt = p.text.strip()
    if not txt:
        continue
    if txt in {"[", "]"}:
        removals.append(p)
    elif txt.startswith("Evaluated: Workbook Assignment"):
        removals.append(p)
    elif txt.startswith("Describe your evaluation methodology"):
        removals.append(p)
    elif txt.startswith("Execute some baseline experiments"):
        removals.append(p)
    elif txt.startswith("Describe your project architecture"):
        removals.append(p)
    elif txt.startswith("Start implementation of your proposed solution"):
        removals.append(p)
    elif txt.startswith("Describe your project implementation plan"):
        removals.append(p)
    elif txt.startswith("Setting up a programming and execution environment."):
        removals.append(p)
    elif txt.startswith("Acquiring development tools."):
        removals.append(p)
    elif txt.startswith("Obtaining a hardware prototyping and simulation environment."):
        removals.append(p)
    elif txt.startswith("Understanding/executing example programs or hardware simulations."):
        removals.append(p)
    elif txt.startswith("Implementing a prototype of your proposed method"):
        removals.append(p)
    elif txt.startswith("Include your project schedule here."):
        removals.append(p)

for p in removals:
    p._element.getparent().remove(p._element)

doc.save(str(OUT))
print(OUT)
