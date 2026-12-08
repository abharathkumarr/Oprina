"""
Generates two diagrams for Chapter 5 (Evaluation Methodology and Materials),
built entirely from facts already stated in that chapter's text (Section
5.2 Test Environment and Materials, Section 5.3 Evaluation Procedures): the
three systems compared, where each one runs and what it calls, and the
dataset/metrics structure of the comparison. No new facts are introduced
here; this only visualizes what Chapter 5 already describes in prose.

Usage:
    python3 docs/_make_evaluation_methodology_diagrams.py

Output:
    docs/images/eval_environment_diagram.png
    docs/images/eval_procedure_diagram.png
"""
import os

os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(__file__), ".mplconfig"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT_DIR = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)


def draw_box(ax, x, y, w, h, title, lines, title_color="#2d2d2d", face="white", fontsize=9):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
                          linewidth=1.2, edgecolor="#333333", facecolor=face)
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.18, title, ha="center", va="top",
            fontsize=fontsize, fontweight="bold", color="white",
            bbox=dict(boxstyle="round,pad=0.3", facecolor=title_color, edgecolor="none"))
    for i, line in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.60 - i * 0.26, line, ha="center", va="top", fontsize=8)


def eval_environment_diagram():
    """Section 5.2: the three systems, where each runs, and what each one
    calls, all pointed at the same live, OAuth-connected Gmail account."""
    fig, ax = plt.subplots(figsize=(10, 6.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    ax.set_title("Oprina Evaluation Environment (Section 5.2)\n"
                  "Three systems, same live Gmail account, same day",
                  fontsize=12, fontweight="bold", pad=12)

    draw_box(ax, 0.3, 4.6, 2.9, 2.4,
              "Baseline A (rule-based)",
              ["Python regex/keyword matcher", "Runs entirely locally", "No network calls", "No LLM"],
              title_color="#8e44ad")

    draw_box(ax, 3.55, 4.6, 2.9, 2.4,
              "Baseline B (single-agent LLM)",
              ["Runs locally, Python 3.11", "Single Gemini function-calling turn", "Calls Vertex AI Gemini API",
               "directly (gemini-2.5-flash)", "4 declared tools, no routing"],
              title_color="#2980b9")

    draw_box(ax, 6.8, 4.6, 2.9, 2.4,
              "Oprina (multi-agent)",
              ["Deployed to Vertex AI Agent", "Engine (us-central1)", "Root agent routes to Email", "agent's full 34-tool layer",
               "gemini-2.5-flash"],
              title_color="#27ae60")

    draw_box(ax, 2.9, 1.0, 4.2, 2.1,
              "Same live, OAuth-connected Gmail account",
              ["Project: gen-lang-client-0656492835", "Same 8-case email-workflow dataset",
               "All three systems tested same day", "(Section 5.2.1)"],
              title_color="#d35400")

    for x_center in (1.75, 5.0, 8.25):
        ax.annotate("", xy=(5.0, 3.1), xytext=(x_center, 4.6),
                    arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.2,
                                     connectionstyle="arc3,rad=0.0" if x_center == 5.0 else
                                     ("arc3,rad=0.15" if x_center < 5.0 else "arc3,rad=-0.15")))

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "eval_environment_diagram.png")
    plt.savefig(out, dpi=200, facecolor="white")
    plt.close()
    print("Saved:", out)


def eval_procedure_diagram():
    """Section 5.3: the 8-case dataset (4 original + 4 added for
    generalization), run once per system, scored on four separate criteria."""
    fig, ax = plt.subplots(figsize=(10, 7.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9.4)
    ax.axis("off")
    ax.set_title("Oprina Evaluation Procedure (Section 5.3)\n"
                  "8-case dataset, run once per system, scored on 4 criteria",
                  fontsize=12, fontweight="bold", pad=12)

    draw_box(ax, 0.4, 6.9, 4.1, 2.0,
              "Original 4 cases",
              ["send", "list", "search", "profile"],
              title_color="#2980b9")
    draw_box(ax, 5.5, 6.9, 4.1, 2.0,
              "4 added cases (generalization)",
              ["reply", "mark-as-read", "delete", "star"],
              title_color="#c0392b")

    ax.annotate("", xy=(5.0, 6.0), xytext=(2.45, 6.9),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.2, connectionstyle="arc3,rad=0.1"))
    ax.annotate("", xy=(5.0, 6.0), xytext=(7.55, 6.9),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.2, connectionstyle="arc3,rad=-0.1"))

    draw_box(ax, 3.0, 4.6, 4.0, 1.4,
              "8-case email-workflow dataset",
              ["Run once per case, per system", "(Baseline A, Baseline B, Oprina)"],
              title_color="#34495e")

    ax.annotate("", xy=(5.0, 3.6), xytext=(5.0, 4.6),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.2))

    metrics = [
        ("Exact tool-match", "Invoked precisely the\nrecorded expected tool", "#2f6f8f"),
        ("Capability-adjusted", "Credits a safer but\ndifferently labeled action", "#d9783a"),
        ("Argument accuracy", "Among correctly-selected\ntools, params matched", "#27ae60"),
        ("Operation coverage", "Fraction of the 8 types a\nsystem can even attempt", "#8e44ad"),
    ]
    box_w = 2.2
    gap = 0.15
    start_x = (10 - (box_w * 4 + gap * 3)) / 2
    for i, (title, desc, color) in enumerate(metrics):
        x = start_x + i * (box_w + gap)
        draw_box(ax, x, 1.1, box_w, 2.3, title, desc.split("\n"), title_color=color, fontsize=8.5)
        ax.annotate("", xy=(x + box_w / 2, 3.4), xytext=(5.0, 3.6),
                    arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.0, connectionstyle="arc3,rad=0.0"))

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "eval_procedure_diagram.png")
    plt.savefig(out, dpi=200, facecolor="white")
    plt.close()
    print("Saved:", out)


if __name__ == "__main__":
    eval_environment_diagram()
    eval_procedure_diagram()
