"""Axes-level seaborn — pair seaborn with matplotlib subplots.

Run:
    uv run python 05-seaborn/practicals/01_axes_level.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

OUT = Path(__file__).parent / "output"
OUT.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid", context="talk")


def main() -> None:
    df = sns.load_dataset("tips")
    df = df.assign(tip_pct=lambda d: d["tip"] / d["total_bill"] * 100)

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    sns.scatterplot(data=df, x="total_bill", y="tip", hue="sex",
                    size="size", sizes=(40, 220), alpha=0.7, ax=axes[0])
    axes[0].set_title("Bill vs tip")

    sns.histplot(data=df, x="tip_pct", kde=True, bins=30, ax=axes[1])
    axes[1].set_title("Tip % distribution")

    sns.boxplot(data=df, x="day", y="tip_pct", hue="time",
                order=["Thur", "Fri", "Sat", "Sun"], ax=axes[2])
    axes[2].set_title("Tip % by day / shift")

    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    out = OUT / "axes_level.png"
    fig.savefig(out, dpi=130); plt.close(fig)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
