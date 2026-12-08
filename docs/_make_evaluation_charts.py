"""Regenerate Workbook 2 evaluation accuracy/latency charts with larger labels."""
import os

os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(__file__), ".mplconfig"))

import matplotlib.pyplot as plt
import numpy as np

DOCS_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(DOCS_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)

systems = ["Baseline A\n(rule-based)", "Baseline B\n(single-agent LLM)", "Oprina\n(multi-agent)"]
exact = [50, 0, 75]
adjusted = [50, 50, 100]

# Latency: Baseline A is deterministic local (effectively ~0);
# Baseline B / Oprina from live comparison JSON medians with min/max ranges.
latency_median = [0.01, 1.83, 7.02]
latency_min = [0.01, 1.13, 4.26]
latency_max = [0.01, 5.41, 9.16]


def style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)


def make_accuracy():
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    x = np.arange(len(systems))
    width = 0.36
    bars1 = ax.bar(x - width / 2, exact, width, label="Exact tool-match (raw)", color="#2f6f8f")
    bars2 = ax.bar(x + width / 2, adjusted, width, label="Capability-adjusted accuracy", color="#d9783a")

    ax.set_ylabel("Accuracy on 8-case live evaluation (%)", fontsize=13)
    ax.set_title(
        "WB2-6: Tool-Selection Accuracy, Live Evaluation\n"
        "(same 8 prompts, same live Gmail account, same day)",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(systems, fontsize=12)
    ax.set_ylim(0, 115)
    ax.tick_params(axis="y", labelsize=12)
    ax.legend(fontsize=11, loc="upper left")
    style_axes(ax)

    for bars in (bars1, bars2):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 2,
                f"{h:.0f}%",
                ha="center",
                va="bottom",
                fontsize=11,
                fontweight="bold",
            )

    out = os.path.join(IMAGES_DIR, "wb2_evaluation_accuracy.png")
    plt.tight_layout()
    plt.savefig(out, dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(out)


def make_latency():
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    x = np.arange(len(systems))
    yerr = [
        [m - lo for m, lo in zip(latency_median, latency_min)],
        [hi - m for m, hi in zip(latency_median, latency_max)],
    ]
    bars = ax.bar(
        x,
        latency_median,
        color="#2f6f8f",
        edgecolor="#1d4458",
        width=0.55,
        yerr=yerr,
        capsize=6,
        error_kw=dict(elinewidth=1.4, ecolor="#1d4458"),
    )

    ax.set_ylabel("Latency, seconds (median, range)", fontsize=13)
    ax.set_title(
        "WB2-6: Median Latency, Live Evaluation\n"
        "(same 8 prompts, same live Gmail account, same day)",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(systems, fontsize=12)
    ax.set_ylim(0, 11)
    ax.tick_params(axis="y", labelsize=12)
    style_axes(ax)

    for bar, med in zip(bars, latency_median):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            med + 0.25,
            f"{med:.2f}s",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )

    out = os.path.join(IMAGES_DIR, "wb2_evaluation_latency.png")
    plt.tight_layout()
    plt.savefig(out, dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(out)


make_accuracy()
make_latency()
