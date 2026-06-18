"""Seaborn for shape, matplotlib for finish — a heatmap that looks like
something a manager would actually screenshot.

Run:
    uv run python 05-seaborn/practicals/03_polish.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

OUT = Path(__file__).parent / "output"
OUT.mkdir(exist_ok=True)
sns.set_theme(style="white", context="talk")


def main() -> None:
    flights = sns.load_dataset("flights")           # year, month, passengers
    pivot = flights.pivot(index="month", columns="year", values="passengers")

    fig, ax = plt.subplots(figsize=(11, 6))
    sns.heatmap(
        pivot, ax=ax, cmap="rocket_r", annot=True, fmt="d",
        annot_kws={"fontsize": 9}, cbar_kws={"label": "passengers (thousands)"},
        linewidths=0.4, linecolor="white",
    )
    ax.set_title("Air passengers 1949–1960: clear seasonality + strong upward trend",
                 loc="left", fontsize=14, pad=14)
    ax.set_xlabel("")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(OUT / "polish_heatmap.png", dpi=130); plt.close(fig)
    print(f"wrote {OUT}/polish_heatmap.png")


if __name__ == "__main__":
    main()
