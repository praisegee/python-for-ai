"""The chart zoo — one chart per question type.

Run:
    uv run python 04-matplotlib/practicals/02_chart_zoo.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).parent / "output"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(seed=2024)


def bar_how_much() -> None:
    cats = ["A", "B", "C", "D", "E"]
    vals = [27, 14, 31, 19, 9]
    fig, ax = plt.subplots(figsize=(7, 4))
    order = np.argsort(vals)[::-1]
    ax.bar([cats[i] for i in order], [vals[i] for i in order], color="steelblue")
    ax.set_title("How much per category? Sorted bar.")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / "zoo_bar.png", dpi=130); plt.close(fig)


def line_trend() -> None:
    x = np.arange(1, 25)
    y = 100 + np.cumsum(rng.normal(0, 4, 24))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x, y, marker="o")
    ax.axhline(y.mean(), color="red", linestyle="--", alpha=0.6, label=f"mean = {y.mean():.1f}")
    ax.set_title("Trend over 24 months (with mean reference)")
    ax.set_xlabel("month"); ax.set_ylabel("value")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / "zoo_line.png", dpi=130); plt.close(fig)


def hist_distribution() -> None:
    data = rng.normal(loc=50, scale=12, size=5000)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(data, bins=40, color="steelblue", edgecolor="white")
    ax.axvline(np.median(data), color="red", linestyle="--",
               label=f"median = {np.median(data):.1f}")
    ax.set_title("Distribution of scores")
    ax.set_xlabel("score"); ax.set_ylabel("count")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / "zoo_hist.png", dpi=130); plt.close(fig)


def scatter_relationship() -> None:
    x = rng.uniform(0, 100, 200)
    y = 2.0 * x + rng.normal(0, 20, 200)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(x, y, alpha=0.5, edgecolor="white")
    # Add OLS line
    m, b = np.polyfit(x, y, 1)
    xs = np.array([x.min(), x.max()])
    ax.plot(xs, m * xs + b, color="red", label=f"y = {m:.2f}x + {b:.2f}")
    ax.set_title("X vs Y with regression line")
    ax.set_xlabel("x"); ax.set_ylabel("y")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / "zoo_scatter.png", dpi=130); plt.close(fig)


def heatmap_relationships() -> None:
    cols = ["a", "b", "c", "d", "e"]
    M = rng.normal(size=(200, 5))
    corr = np.corrcoef(M, rowvar=False)
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(5)); ax.set_yticks(range(5))
    ax.set_xticklabels(cols); ax.set_yticklabels(cols)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f"{corr[i, j]:.2f}", ha="center", va="center",
                    color="white" if abs(corr[i, j]) > 0.5 else "black")
    fig.colorbar(im, ax=ax, fraction=0.046)
    ax.set_title("Correlation heatmap")
    fig.tight_layout(); fig.savefig(OUT / "zoo_heatmap.png", dpi=130); plt.close(fig)


if __name__ == "__main__":
    bar_how_much()
    line_trend()
    hist_distribution()
    scatter_relationship()
    heatmap_relationships()
    print(f"wrote charts to {OUT}/")
