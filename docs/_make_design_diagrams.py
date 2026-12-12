"""
Generates two design diagrams for Chapter 4 (Project Design) directly from the
verified project source: the Supabase schema (backend/migrations/*.sql) and
the backend's actual folder/file structure. No fields, classes, or
relationships are invented; every box/column below traces to a real file.

Usage:
    python3 docs/_make_design_diagrams.py

Output:
    docs/images/db_er_diagram.png
    docs/images/middle_tier_components.png
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

OUT_DIR = os.path.join(os.path.dirname(__file__), "images")


def draw_box(ax, x, y, w, h, title, lines, title_color="#2d2d2d", face="white"):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                          linewidth=1.2, edgecolor="#333333", facecolor=face)
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.16, title, ha="center", va="top",
            fontsize=10, fontweight="bold", color="white",
            bbox=dict(boxstyle="round,pad=0.25", facecolor=title_color, edgecolor="none"))
    for i, line in enumerate(lines):
        ax.text(x + 0.08, y + h - 0.45 - i * 0.22, line, ha="left", va="top", fontsize=8)


def er_diagram():
    fig, ax = plt.subplots(figsize=(10, 7.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("Oprina Database Entity-Relationship Diagram (Supabase / PostgreSQL)",
                  fontsize=12, fontweight="bold", pad=14)

    tables = {
        "users": dict(
            x=3.6, y=5.6, w=2.8, h=2.2, color="#8e44ad",
            cols=["PK id (UUID)", "email (unique)", "full_name", "has_google_oauth",
                  "gmail_tokens (JSONB)", "calendar_tokens (JSONB)", "created_at"],
        ),
        "sessions": dict(
            x=0.3, y=3.0, w=2.6, h=1.9, color="#2980b9",
            cols=["PK id (UUID)", "FK user_id -> users.id", "vertex_session_id",
                  "status", "title"],
        ),
        "messages": dict(
            x=3.6, y=2.8, w=2.8, h=2.1, color="#27ae60",
            cols=["PK id (UUID)", "FK session_id -> sessions.id", "FK user_id -> users.id",
                  "role (user/assistant)", "content", "message_index"],
        ),
        "user_avatar_quotas": dict(
            x=0.3, y=0.4, w=2.9, h=1.7, color="#d35400",
            cols=["PK id (UUID)", "FK user_id -> users.id (unique)",
                  "total_seconds_used", "quota_exhausted"],
        ),
        "avatar_sessions": dict(
            x=6.9, y=2.9, w=2.9, h=2.0, color="#c0392b",
            cols=["PK id (UUID)", "FK user_id -> users.id", "heygen_session_id",
                  "started_at / ended_at", "status"],
        ),
    }
    for name, t in tables.items():
        draw_box(ax, t["x"], t["y"], t["w"], t["h"], name, t["cols"], title_color=t["color"])

    def arrow(t1, t2, label=""):
        a = tables[t1]
        b = tables[t2]
        ax1, ay1 = a["x"] + a["w"] / 2, a["y"]
        ax2, ay2 = b["x"] + b["w"] / 2, b["y"] + b["h"]
        if ay1 == ay2:
            ay1 = a["y"] + a["h"] / 2
            ay2 = b["y"] + b["h"] / 2
        arr = FancyArrowPatch((ax1, ay1), (ax2, ay2), arrowstyle="-|>", mutation_scale=14,
                               color="#555555", linewidth=1.1, connectionstyle="arc3,rad=0.05")
        ax.add_patch(arr)

    # users 1 -> N sessions
    ax.annotate("", xy=(2.9, 4.0), xytext=(3.6, 5.6),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.1))
    # users 1 -> N messages
    ax.annotate("", xy=(4.6, 4.9), xytext=(4.6, 5.6),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.1))
    # sessions 1 -> N messages
    ax.annotate("", xy=(3.6, 3.8), xytext=(2.9, 3.8),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.1))
    # users 1 -> 1 user_avatar_quotas
    ax.annotate("", xy=(1.7, 2.1), xytext=(3.8, 5.6),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.1, connectionstyle="arc3,rad=-0.3"))
    # users 1 -> N avatar_sessions
    ax.annotate("", xy=(8.0, 4.9), xytext=(6.2, 5.9),
                arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.1, connectionstyle="arc3,rad=0.2"))

    legend_elems = [Line2D([0], [0], color="#555555", lw=1.5, marker=">", markersize=6,
                            label="Foreign key reference (ON DELETE CASCADE)")]
    ax.legend(handles=legend_elems, loc="lower right", fontsize=8, frameon=False)

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "db_er_diagram.png")
    plt.savefig(out, dpi=160)
    plt.close()
    print("Saved:", out)


def middle_tier_diagram():
    fig, ax = plt.subplots(figsize=(9, 9.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12.4)
    ax.axis("off")
    ax.set_title("Oprina Backend Middle-Tier Component Diagram (FastAPI)",
                  fontsize=12, fontweight="bold", pad=14)

    layers = [
        ("API Layer (backend/app/api/endpoints/)", "#2980b9", 9.2, 2.0,
         ["auth.py", "oauth.py", "sessions.py", "user.py", "voice.py", "avatar.py", "health.py"]),
        ("Core Services Layer (backend/app/core/services/)", "#27ae60", 6.8, 2.0,
         ["agent_service.py", "voice_service.py", "avatar_service.py",
          "google_oauth_service.py", "user_service.py", "background_tasks.py"]),
        ("Data Layer (backend/app/core/database/repositories/)", "#d35400", 4.4, 2.0,
         ["user_repository.py", "session_repository.py", "message_repository.py",
          "avatar_repository.py", "token_repository.py"]),
        ("Integrations Layer (backend/app/core/integrations/)", "#8e44ad", 2.0, 2.0,
         ["client.py (Vertex AI agent_engines client)", "speech/ (Google Cloud STT/TTS client)"]),
    ]
    for title, color, y, h, items in layers:
        draw_box(ax, 0.6, y, 8.8, h, title, items, title_color=color)

    # Arrows showing the call direction, top to bottom, placed in the gaps between boxes
    ax.annotate("", xy=(5.0, 9.2), xytext=(5.0, 8.8),
                arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.4))
    ax.annotate("", xy=(5.0, 6.8), xytext=(5.0, 6.4),
                arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.4))
    ax.annotate("", xy=(5.0, 4.4), xytext=(5.0, 4.0),
                arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.4))

    # Incoming request, above the top box
    ax.text(5.0, 11.9, "HTTP request from React/TypeScript frontend", ha="center", fontsize=9,
            style="italic", color="#444")
    ax.annotate("", xy=(5.0, 11.2), xytext=(5.0, 11.6),
                arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.4))

    # External systems, below the bottom box
    ax.text(5.0, 1.55,
            "External systems: Vertex AI Agent Engine, Google Cloud Speech-to-Text/Text-to-Speech,\n"
            "Supabase (PostgreSQL + Auth), HeyGen streaming API, Gmail API, Google Calendar API",
            ha="center", va="top", fontsize=8, color="#444")

    plt.tight_layout()
    out = os.path.join(OUT_DIR, "middle_tier_components.png")
    plt.savefig(out, dpi=160)
    plt.close()
    print("Saved:", out)


if __name__ == "__main__":
    er_diagram()
    middle_tier_diagram()
