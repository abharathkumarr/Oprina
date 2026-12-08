"""
Generates diagrams for Chapter 6 (Results) and Chapter 7 (Discussion), built
entirely from facts already stated in those chapters' text and in Table 1:
  - Chapter 6 (Section 6.1.1 / Chapter6Note1): how each system handled the
    four operations added specifically to test generalization beyond each
    system's original design scope (reply, mark-as-read, delete, star).
  - Chapter 7 (Section 7.1.1): the coverage-vs-latency trade-off described in
    prose ("coverage comes at a measured latency cost").
  - Chapter 7 (Section 7.2, referencing 4.4.2): the two complementary,
    independent data-isolation layers (application-layer filtering vs.
    database-level row-level security).
No new facts are introduced; this only visualizes what the report's text and
Table 1 already state.

Usage:
    python3 docs/_make_results_discussion_diagrams.py

Output:
    docs/images/generalization_matrix.png
    docs/images/coverage_latency_tradeoff.png
    docs/images/data_isolation_layers.png
"""
import os

os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(__file__), ".mplconfig"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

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


def generalization_matrix():
    """Chapter 6.1.1 / Chapter6Note1: outcome of each system on the four
    operations added specifically to test generalization."""
    systems = ["Baseline A\n(rule-based)", "Baseline B\n(single-agent LLM)", "Oprina\n(multi-agent)"]
    ops = ["reply", "mark-as-read", "delete", "star"]

    # Outcome per system, same for all four added ops per the report's text:
    # Baseline A always defaults to its 'list messages' rule (wrong, silent).
    # Baseline B has no declared tool for any of the four (cannot attempt).
    # Oprina selects the correct underlying tool for all four.
    outcomes = {
        "Baseline A\n(rule-based)": ("Wrong (defaults to\n'list messages')", "#c0392b"),
        "Baseline B\n(single-agent LLM)": ("Cannot attempt\n(no tool declared)", "#7f8c8d"),
        "Oprina\n(multi-agent)": ("Correct tool\nselected", "#27ae60"),
    }

    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("Generalization Test Results: 4 Operations Added Beyond Original Design Scope\n"
                  "(Section 6.1.1 / Table 1 footnote)", fontsize=12, fontweight="bold", pad=10)

    col_w = 1.75
    row_h = 0.9
    x0 = 2.3
    y0 = 3.9

    # Column headers (operations)
    for j, op in enumerate(ops):
        ax.text(x0 + j * col_w + col_w / 2, y0 + 0.5, op, ha="center", va="bottom",
                fontsize=10, fontweight="bold")

    # Row labels + cells
    for i, sysname in enumerate(systems):
        y = y0 - i * row_h
        ax.text(x0 - 0.15, y - row_h / 2 + 0.1, sysname, ha="right", va="center",
                fontsize=9, fontweight="bold")
        label, color = outcomes[sysname]
        for j in range(len(ops)):
            x = x0 + j * col_w
            rect = Rectangle((x, y - row_h + 0.05), col_w - 0.1, row_h - 0.1,
                              facecolor=color, alpha=0.85, edgecolor="#333333", linewidth=0.8)
            ax.add_patch(rect)
            ax.text(x + (col_w - 0.1) / 2, y - row_h / 2 + 0.03, label, ha="center", va="center",
                    fontsize=7, color="white", fontweight="bold")

    ax.text(5.5, 0.35,
            "Same outcome across all four added operations per system, as described in Section 6.1.1.",
            ha="center", fontsize=8, style="italic", color="#444")

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "generalization_matrix.png")
    plt.savefig(out, dpi=200, facecolor="white")
    plt.close()
    print("Saved:", out)


def coverage_latency_tradeoff():
    """Chapter 7.1.1: the coverage-vs-latency trade-off, using the exact
    median-latency and operation-coverage numbers from Table 1."""
    systems = ["Baseline A (rule-based)", "Baseline B (single-agent LLM)", "Oprina (multi-agent)"]
    latency = [0.01, 1.83, 7.02]
    coverage_pct = [50, 50, 100]  # 4/8, 4/8, 8/8, from Table 1 "Covers all 8 ops?"
    colors = ["#8e44ad", "#2980b9", "#27ae60"]

    fig, ax = plt.subplots(figsize=(9, 6.2))
    for x, y, c, label in zip(latency, coverage_pct, colors, systems):
        ax.scatter([x], [y], s=260, color=c, edgecolor="#222222", linewidth=1.2, zorder=3)
        ax.annotate(label, (x, y), textcoords="offset points", xytext=(0, 16),
                    ha="center", fontsize=10, fontweight="bold")
        ax.annotate(f"{y}% coverage\n{x:.2f}s median", (x, y), textcoords="offset points",
                    xytext=(0, -32), ha="center", fontsize=8.5, color="#444")

    ax.set_xscale("symlog", linthresh=0.1)
    ax.set_xlabel("Median latency, seconds (log scale)", fontsize=12)
    ax.set_ylabel("Operation coverage (% of 8 Gmail operation types)", fontsize=12)
    ax.set_title("Coverage-vs-Latency Trade-off Across Systems (Section 7.1.1)\n"
                  "Oprina's full operation coverage comes at a measured latency cost",
                  fontsize=12, fontweight="bold", pad=12)
    ax.set_ylim(30, 115)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "coverage_latency_tradeoff.png")
    plt.savefig(out, dpi=200, facecolor="white")
    plt.close()
    print("Saved:", out)


def data_isolation_layers():
    """Chapter 7.2 / 4.4.2: the two independent, complementary data-isolation
    layers and which access path each one actually protects."""
    fig, ax = plt.subplots(figsize=(10, 7.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.9, 8.0)
    ax.axis("off")
    ax.set_title("Two Complementary Data-Isolation Layers (Sections 4.4.2 / 7.2)",
                  fontsize=12, fontweight="bold", pad=12)

    draw_box(ax, 0.4, 5.6, 4.2, 1.8,
              "FastAPI backend",
              ["Connects to Supabase with a", "service-role key", "(bypasses RLS by design)"],
              title_color="#2980b9")
    draw_box(ax, 5.4, 5.6, 4.2, 1.8,
              "Any other / direct access path",
              ["Uses anon or authenticated", "Supabase key directly", "(not the backend's service role)"],
              title_color="#7f8c8d")

    draw_box(ax, 0.4, 3.0, 4.2, 2.0,
              "Layer 1: Application-layer filtering",
              ["Every repository query filtered", "by WHERE user_id = ... from the", "validated JWT",
               "The real protection for all", "backend traffic"],
              title_color="#27ae60")
    draw_box(ax, 5.4, 3.0, 4.2, 2.0,
              "Layer 2: Row-level security (RLS)",
              ["Policies keyed on auth.uid()", "across all 5 Supabase tables",
               "Defense-in-depth for any access", "path outside the backend"],
              title_color="#d35400")

    ax.annotate("", xy=(2.5, 5.0), xytext=(2.5, 5.6),
                arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.3))
    ax.annotate("", xy=(7.5, 5.0), xytext=(7.5, 5.6),
                arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.3))

    draw_box(ax, 2.9, 0.4, 4.2, 2.0,
              "Supabase PostgreSQL database",
              ["users, sessions, messages,", "user_avatar_quotas, avatar_sessions"],
              title_color="#34495e")
    ax.annotate("", xy=(4.3, 2.4), xytext=(2.5, 3.0),
                arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.1, connectionstyle="arc3,rad=0.15"))
    ax.annotate("", xy=(5.7, 2.4), xytext=(7.5, 3.0),
                arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.1, connectionstyle="arc3,rad=-0.15"))

    ax.text(5.0, -0.5,
            "Neither layer is an absolute guarantee on its own: filtering is only as correct as the\n"
            "repository code that implements it, and RLS is only effective for connections it is actually enforced on.",
            ha="center", va="center", fontsize=8, style="italic", color="#444")

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "data_isolation_layers.png")
    plt.savefig(out, dpi=200, facecolor="white")
    plt.close()
    print("Saved:", out)


if __name__ == "__main__":
    generalization_matrix()
    coverage_latency_tradeoff()
    data_isolation_layers()
