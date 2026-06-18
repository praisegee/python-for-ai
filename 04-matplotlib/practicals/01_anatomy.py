"""Figure / Axes anatomy. Object-oriented matplotlib only.

Run:
    uv run python 04-matplotlib/practicals/01_anatomy.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).parent / "output"
OUT.mkdir(exist_ok=True)


def single_axes() -> None:
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.linspace(0, 4 * np.pi, 200)
    ax.plot(x, np.sin(x), label="sin")
    ax.plot(x, np.cos(x), label="cos", linestyle="--")
    ax.set_title("Sin and Cos in one Axes")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend()
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "01_single_axes.png", dpi=130)
    plt.close(fig)


def subplots_grid() -> None:
    fig, axes = plt.subplots(2, 2, figsize=(10, 6), sharex=True, sharey=True)
    rng = np.random.default_rng(0)
    titles = ["normal", "uniform", "exponential", "gamma(2)"]
    samples = [
        rng.normal(size=1000),
        rng.uniform(size=1000),
        rng.exponential(size=1000),
        rng.gamma(2.0, size=1000),
    ]
    for ax, s, title in zip(axes.flat, samples, titles):
        ax.hist(s, bins=40, color="steelblue", edgecolor="white")
        ax.set_title(title)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Four sample distributions, shared x/y", fontsize=14)
    fig.tight_layout()
    fig.savefig(OUT / "02_subplots.png", dpi=130)
    plt.close(fig)


def twin_axes_done_carefully() -> None:
    """Two metrics on one chart. Use sparingly — usually misleading."""
    fig, ax1 = plt.subplots(figsize=(9, 4))
    months = np.arange(1, 13)
    revenue = 100 + np.cumsum(np.random.default_rng(7).normal(5, 4, 12))
    churn = 0.05 + 0.01 * np.sin(months) + np.random.default_rng(8).normal(0, 0.005, 12)

    color1, color2 = "tab:blue", "tab:red"
    ax1.plot(months, revenue, color=color1, marker="o", label="revenue ($K)")
    ax1.set_xlabel("month")
    ax1.set_ylabel("revenue ($K)", color=color1)
    ax1.tick_params(axis="y", labelcolor=color1)

    ax2 = ax1.twinx()
    ax2.plot(months, churn, color=color2, marker="s", label="churn rate")
    ax2.set_ylabel("churn rate", color=color2)
    ax2.tick_params(axis="y", labelcolor=color2)

    ax1.set_title("Revenue vs churn — twin axes (use sparingly)")
    fig.tight_layout()
    fig.savefig(OUT / "03_twin_axes.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    single_axes()
    subplots_grid()
    twin_axes_done_carefully()
    print(f"wrote charts to {OUT}/")
