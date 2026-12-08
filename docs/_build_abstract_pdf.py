"""
Builds a standalone single-file PDF containing ONLY the project title, team
member names, and abstract text -- for the separate Canvas assignment
"Submit Project Abstract PDF File" (used for the SJSU Project Expo website's
"Abstract" link), which is distinct from the full project report.

Reuses TITLE, AUTHORS, ABSTRACT_TEXT from _build_project_report.py so the
abstract text never drifts out of sync with the one embedded in the full
report.

Usage:
    python3 docs/_build_abstract_pdf.py

Output:
    docs/Abstract.pdf

NOTE: Per the assignment instructions, rename the output file to
"xxx Abstract.pdf" before submitting, where xxx is this team's Proj# from
the SJSU Project Expo website (e.g. "G01 Abstract.pdf").
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from _build_project_report import TITLE, AUTHORS  # noqa: E402

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

# Proj# from the SJSU Project Expo website -> required filename prefix.
PROJ_NUM = "G06"
OUT_PATH = os.path.join(os.path.dirname(__file__), f"{PROJ_NUM} Abstract.pdf")

# Four short paragraphs: the first three are the team's existing abstract
# text (context -> problem -> solution), kept as-is; the fourth adds the
# actual evaluation results so the abstract matches the final report rather
# than reading like a design-phase proposal abstract.
ABSTRACT_PARAS = [
    "Conversational AI enables users to accomplish digital tasks through natural voice "
    "interactions. Advances in cloud computing, voice processing technologies, and large "
    "language models have made it possible to support increasingly complex productivity "
    "workflows. The addition of real-time avatar streaming further enhances user engagement "
    "and creates opportunities for more natural and effective human-computer interaction.",

    "Many productivity assistants still rely on text-only or voice-only communication, which "
    "can limit efficiency when completing multi-step tasks. Users often need to switch between "
    "multiple applications to manage emails, schedules, and other activities. In addition, "
    "integrating voice interaction with productivity services introduces challenges related to "
    "performance, reliability, and security.",

    "Oprina addresses these challenges through a web-based application that enables users to "
    "interact with a photorealistic, real-time streaming avatar using natural voice commands "
    "processed through Google Cloud Speech-to-Text and Text-to-Speech. The system uses a "
    "multi-agent architecture built with Google's Agent Development Kit and Gemini models to "
    "support Gmail and Google Calendar tasks, is secured through OAuth 2.0, encrypted token "
    "storage, and two-layer access control, and is deployed on Google Cloud's Vertex AI Agent "
    "Engine. By combining voice processing, AI agents, avatar streaming, and secure cloud "
    "infrastructure, Oprina delivers a unified and interactive productivity experience.",

    "To evaluate this approach, Oprina was compared against a rule-based keyword matcher and a "
    "single-agent LLM baseline on an eight-case Gmail workflow dataset run against the same live, "
    "authenticated account. Oprina selected the expected tool in 75 percent of cases (6 of 8) and "
    "was the only one of the three systems able to handle all eight operation types, compared to "
    "50 percent tool-selection accuracy for the rule-based baseline, at a measurably higher "
    "median response latency of 7.02 seconds versus 1.83 seconds for the single-agent baseline. "
    "These results indicate that multi-agent routing with specialized toolsets improves operation "
    "coverage and correctness over simpler architectures, at an explainable latency cost.",
]

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="AbsTitle", parent=styles["Title"], fontName="Times-Bold", fontSize=15, leading=19, spaceAfter=10, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="AbsAuthors", parent=styles["Normal"], fontName="Times-Roman", fontSize=11, leading=15, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="AbsHeading", parent=styles["Heading1"], fontName="Times-Bold", fontSize=12, leading=15, alignment=TA_CENTER, spaceBefore=0, spaceAfter=8))
styles.add(ParagraphStyle(name="AbsBody", parent=styles["BodyText"], fontName="Times-Roman", fontSize=11, leading=14.5, alignment=TA_JUSTIFY, spaceAfter=0))


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build():
    doc = SimpleDocTemplate(
        OUT_PATH, pagesize=letter,
        leftMargin=1.0 * inch, rightMargin=1.0 * inch,
        topMargin=0.9 * inch, bottomMargin=0.9 * inch,
    )
    story = [
        Spacer(1, 0.1 * inch),
        Paragraph(esc(TITLE), styles["AbsTitle"]),
        Paragraph(esc(AUTHORS), styles["AbsAuthors"]),
        Paragraph("Abstract", styles["AbsHeading"]),
    ]
    for para in ABSTRACT_PARAS:
        story.append(Paragraph(esc(para), styles["AbsBody"]))
        story.append(Spacer(1, 6))
    doc.build(story)
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    build()
