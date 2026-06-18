"""Bad chart vs good chart, same data.

Run:
    uv run python 04-matplotlib/practicals/03_storytelling.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).parent / "output"
OUT.mkdir(exist_ok=True)


def make_data():
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    rng = np.random.default_rng(11)
    base = np.linspace(80, 95, 12) + rng.normal(0, 2, 12)
    new = np.linspace(80, 130, 12) + rng.normal(0, 2, 12)
    return months, base, new


def bad_chart() -> None:
    months, base, new = make_data()
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(months, base, color="lime", linewidth=4, marker="*",
            markersize=18, label="OLD")
    ax.plot(months, new, color="magenta", linewidth=4, marker="X",
            markersize=18, label="NEW")
    ax.set_title("data results", fontsize=22)
    ax.grid(True, which="both", linestyle=":", linewidth=2)
    ax.legend(loc="lower right", fontsize=16)
    ax.set_facecolor("#fffbcc")
    fig.tight_layout(); fig.savefig(OUT / "story_bad.png", dpi=130); plt.close(fig)


def good_chart() -> None:
    months, base, new = make_data()
    delta = new[-1] - base[-1]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(months, base, color="#999999", linewidth=2, label="Old onboarding")
    ax.plot(months, new, color="#1f77b4", linewidth=2.5, label="New onboarding")
    ax.scatter([months[-1]], [new[-1]], color="#1f77b4", zorder=5)
    ax.annotate(f"+{delta:.0f} users / mo\nvs control",
                xy=(11, new[-1]), xytext=(8.2, new[-1] - 8),
                arrowprops=dict(arrowstyle="->", color="#1f77b4"),
                fontsize=11, color="#1f77b4")
    ax.set_title(f"New onboarding lifted monthly signups by {delta:.0f} (Dec)",
                 fontsize=13, loc="left")
    ax.set_ylabel("Monthly signups")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout(); fig.savefig(OUT / "story_good.png", dpi=130); plt.close(fig)


if __name__ == "__main__":
    bad_chart()
    good_chart()
    print(f"compare {OUT}/story_bad.png vs {OUT}/story_good.png")
