import os

os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(__file__), ".mplconfig"))

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


DOCS_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(DOCS_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)


def make_gantt(title, months, tasks, output_name):
    fig_height = max(8.5, 0.55 * len(tasks) + 2.6)
    fig, ax = plt.subplots(figsize=(14, fig_height))

    bar_color = "#2f6f8f"
    y_positions = list(range(len(tasks)))[::-1]

    for idx, task in enumerate(tasks):
        y = y_positions[idx]
        start = task["start"]
        months_span = task["end"] - task["start"] + 1
        # Keep bars centered on month ticks (0,1,2,...) without spilling into adjacent months.
        left = start - 0.4
        width = months_span - 0.2
        ax.barh(
            y,
            width,
            left=left,
            height=0.55,
            color=bar_color,
            edgecolor="#1d4458",
            linewidth=0.8,
            align="center",
        )

    ax.set_yticks(y_positions)
    ax.set_yticklabels(
        [f'{task["id"]}. {task["task"]} ({task["owner"]})' for task in tasks],
        fontsize=11.5,
    )
    ax.set_xticks(range(len(months)))
    ax.set_xticklabels(months, fontsize=13, fontweight="bold")
    ax.set_xlim(-0.6, len(months) - 0.4)
    ax.set_ylim(-0.8, len(tasks) - 0.2)
    ax.set_title(title, fontsize=16, fontweight="bold", pad=14)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)

    plt.subplots_adjust(left=0.44, right=0.97, top=0.90, bottom=0.08)
    out = os.path.join(IMAGES_DIR, output_name)
    plt.savefig(out, dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(out)


def make_pert(title, nodes, connections, footnote, output_name, fig_size=(13.5, 6.8), xlim=(0, 13.5), ylim=(0, 7.2)):
    fig, ax = plt.subplots(figsize=fig_size)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    ax.set_title(title, fontsize=15, fontweight="bold", pad=10)

    half_w, half_h = 1.05, 0.75
    colors = {
        "start": ("#e8eef1", "#5a6a72"),
        "crit": ("#2f6f8f", "#ffffff"),
        "par": ("#d9e8ef", "#1d4458"),
    }

    for _key, (x, y, node_title, dur, style) in nodes.items():
        face, text = colors[style]
        box = FancyBboxPatch(
            (x - half_w, y - half_h),
            half_w * 2,
            half_h * 2,
            boxstyle="round,pad=0.02,rounding_size=0.15",
            linewidth=1.2,
            edgecolor="#1d4458",
            facecolor=face,
        )
        ax.add_patch(box)
        ax.text(
            x,
            y + 0.18,
            node_title,
            ha="center",
            va="center",
            fontsize=8.5,
            color=text,
            fontweight="bold",
        )
        if dur:
            ax.text(x, y - 0.45, dur, ha="center", va="center", fontsize=8, color=text)

    def port(key, side, offset=0.0):
        x, y = nodes[key][0], nodes[key][1]
        if side == "right":
            return (x + half_w, y + offset)
        if side == "left":
            return (x - half_w, y + offset)
        if side == "top":
            return (x + offset, y + half_h)
        if side == "bottom":
            return (x + offset, y - half_h)
        raise ValueError(side)

    def straight(src, dst, src_side="right", dst_side="left", color="#1d4458", lw=1.8):
        x1, y1 = port(src, src_side)
        x2, y2 = port(dst, dst_side)
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(arrowstyle="->", color=color, lw=lw, shrinkA=1, shrinkB=1),
        )

    def elbow(points, color="#4c78a8", lw=1.6):
        """Draw an orthogonal polyline ending with an arrowhead."""
        for a, b in zip(points[:-2], points[1:-1]):
            ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, solid_capstyle="round")
        ax.annotate(
            "",
            xy=points[-1],
            xytext=points[-2],
            arrowprops=dict(arrowstyle="->", color=color, lw=lw, shrinkA=0, shrinkB=1),
        )

    for item in connections:
        kind = item[0]
        if kind == "straight":
            _, src, dst = item[:3]
            kwargs = item[3] if len(item) > 3 else {}
            straight(src, dst, **kwargs)
        elif kind == "elbow":
            elbow(item[1], **(item[2] if len(item) > 2 else {}))
        else:
            raise ValueError(kind)

    ax.text(
        (xlim[0] + xlim[1]) / 2,
        1.05,
        footnote,
        ha="center",
        va="center",
        fontsize=10,
        color="#1d4458",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#f3f7f9", edgecolor="#b8c9d2"),
    )

    out = os.path.join(IMAGES_DIR, output_name)
    plt.savefig(out, dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(out)


semester_a_tasks = [
    {"id": 1, "task": "Project setup and architecture design", "owner": "Bharath", "start": 0, "end": 0},
    {"id": 2, "task": "Literature review and Workbook 1", "owner": "All", "start": 0, "end": 0},
    {"id": 3, "task": "Technology selection and baselines", "owner": "All", "start": 0, "end": 0},
    {"id": 4, "task": "Development environment setup", "owner": "Daniel", "start": 0, "end": 0},
    {"id": 5, "task": "ADK agent prototype", "owner": "Krishna", "start": 0, "end": 1},
    {"id": 6, "task": "FastAPI backend development", "owner": "Bharath", "start": 1, "end": 1},
    {"id": 7, "task": "React frontend development", "owner": "Harshitha", "start": 1, "end": 1},
    {"id": 8, "task": "OAuth (Gmail + Calendar)", "owner": "Krishna", "start": 1, "end": 1},
    {"id": 9, "task": "Voice pipeline (STT/TTS)", "owner": "Daniel", "start": 1, "end": 1},
    {"id": 10, "task": "Avatar integration", "owner": "Harshitha", "start": 1, "end": 1},
    {"id": 11, "task": "Supabase and database setup", "owner": "Daniel", "start": 1, "end": 1},
    {"id": 12, "task": "Database security hardening (RLS)", "owner": "Daniel", "start": 1, "end": 1},
    {"id": 13, "task": "Evaluation harness + baselines", "owner": "Krishna", "start": 1, "end": 1},
    {"id": 14, "task": "End-to-end prototype integration", "owner": "All", "start": 2, "end": 2},
    {"id": 15, "task": "Testing and Workbook 2 documentation", "owner": "All", "start": 2, "end": 2},
]

semester_b_tasks = [
    {"id": 1, "task": "Finish multi-agent integration", "owner": "Krishna", "start": 0, "end": 0},
    {"id": 2, "task": "Finish voice pipeline integration", "owner": "Daniel", "start": 0, "end": 0},
    {"id": 3, "task": "Finish avatar integration", "owner": "Harshitha", "start": 0, "end": 1},
    {"id": 4, "task": "Backend hardening", "owner": "Bharath", "start": 0, "end": 1},
    {"id": 5, "task": "Full RLS security review", "owner": "Daniel", "start": 1, "end": 1},
    {"id": 6, "task": "Deploy backend to Cloud Run", "owner": "Daniel", "start": 1, "end": 1},
    {"id": 7, "task": "Deploy agents to Vertex AI", "owner": "Krishna", "start": 1, "end": 1},
    {"id": 8, "task": "Frontend production deployment", "owner": "Harshitha", "start": 1, "end": 1},
    {"id": 9, "task": "Extend evaluation + repeated runs", "owner": "Krishna", "start": 1, "end": 2},
    {"id": 10, "task": "User study design and IRB prep", "owner": "Bharath", "start": 2, "end": 2},
    {"id": 11, "task": "User study execution", "owner": "All", "start": 2, "end": 2},
    {"id": 12, "task": "Data analysis and results write-up", "owner": "Krishna", "start": 2, "end": 3},
    {"id": 13, "task": "Final project report drafting", "owner": "All", "start": 3, "end": 3},
    {"id": 14, "task": "Final presentation and expo prep", "owner": "All", "start": 3, "end": 3},
]


make_gantt(
    "Semester A Gantt Chart (June-August 2026)",
    ["Jun", "Jul", "Aug"],
    semester_a_tasks,
    "wb2_gantt_semester_a.png",
)

make_gantt(
    "Semester B Gantt Chart (September-December 2026)",
    ["Sep", "Oct", "Nov", "Dec"],
    semester_b_tasks,
    "wb2_gantt_semester_b.png",
)

make_pert(
    title="Semester A PERT Chart - Critical Path (Summer 2026)",
    nodes={
        "S": (0.8, 3.4, "Project\nStart", "", "start"),
        "1": (3.2, 3.4, "1. Architecture\n+ Environment", "2 wks", "crit"),
        "2": (5.8, 3.4, "2. Backend\n+ Agent Prototype", "3 wks", "crit"),
        "3": (5.8, 5.7, "3. Frontend/OAuth\nVoice/Avatar", "3 wks", "par"),
        "4": (8.6, 3.4, "4. Integration\n+ RLS + Eval", "3 wks", "crit"),
        "5": (11.4, 3.4, "5. Workbook 2\n+ Demo Ready", "2 wks", "crit"),
    },
    connections=[
        ("straight", "S", "1"),
        ("straight", "1", "2"),
        ("straight", "2", "4"),
        ("straight", "4", "5"),
        # 1 -> 3: up, then right into bottom of parallel box
        (
            "elbow",
            [
                (3.2, 3.4 + 0.75),
                (3.2, 5.7 - 0.75 - 0.25),
                (5.8 - 0.35, 5.7 - 0.75 - 0.25),
                (5.8 - 0.35, 5.7 - 0.75),
            ],
        ),
        # 3 -> 4: down from bottom-right into top of integration
        (
            "elbow",
            [
                (5.8 + 0.35, 5.7 - 0.75),
                (5.8 + 0.35, 3.4 + 0.75 + 0.25),
                (8.6, 3.4 + 0.75 + 0.25),
                (8.6, 3.4 + 0.75),
            ],
        ),
    ],
    footnote=(
        "Critical path: 1 -> 2 -> 4 -> 5  (~10 weeks)\n"
        "Parallel work: Step 3 overlaps Step 2 and feeds into Step 4"
    ),
    output_name="wb2_pert_semester_a.png",
    fig_size=(12.5, 6.9),
    xlim=(0, 12.5),
    ylim=(0, 7.3),
)

make_pert(
    title="Semester B PERT Chart - Critical Path (Fall 2026)",
    nodes={
        "S": (0.6, 3.4, "Semester A\nPrototype", "", "start"),
        "1": (2.9, 3.4, "1. Core Integration\n(agents/voice/avatar)", "4 wks", "crit"),
        "2": (5.3, 3.4, "2. Cloud Deployment\n(backend/agents/UI)", "3 wks", "crit"),
        "3": (5.3, 5.7, "3. Extend Evaluation\n(calendar/cross-agent)", "3 wks", "par"),
        "4": (7.8, 3.4, "4. User Study\nDesign + Execution", "4 wks", "crit"),
        "5": (10.3, 3.4, "5. Data Analysis\n+ Results", "2 wks", "crit"),
        "6": (12.7, 3.4, "6. Final Report\n+ Presentation", "3 wks", "crit"),
    },
    connections=[
        ("straight", "S", "1"),
        ("straight", "1", "2"),
        ("straight", "2", "4"),
        ("straight", "4", "5"),
        ("straight", "5", "6"),
        # 1 -> 3
        (
            "elbow",
            [
                (2.9, 3.4 + 0.75),
                (2.9, 5.7 - 0.75 - 0.25),
                (5.3 - 0.35, 5.7 - 0.75 - 0.25),
                (5.3 - 0.35, 5.7 - 0.75),
            ],
        ),
        # 3 -> 5 (feeds analysis; does not block 2/4)
        (
            "elbow",
            [
                (5.3 + 1.05, 5.7),
                (10.3, 5.7),
                (10.3, 3.4 + 0.75),
            ],
        ),
    ],
    footnote=(
        "Critical path: 1 -> 2 -> 4 -> 5 -> 6  (~16 weeks)\n"
        "Parallel work: Step 3 overlaps Step 2 and feeds results into Step 5 "
        "(does not block deployment/user study)"
    ),
    output_name="wb2_pert_semester_b.png",
    fig_size=(13.8, 6.9),
    xlim=(0, 14.0),
    ylim=(0, 7.3),
)
