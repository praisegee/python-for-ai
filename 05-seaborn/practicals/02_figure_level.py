"""Figure-level seaborn — facets in one call.

Run:
    uv run python 05-seaborn/practicals/02_figure_level.py
"""

from __future__ import annotations

from pathlib import Path

import seaborn as sns

OUT = Path(__file__).parent / "output"
OUT.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid", context="notebook")


def main() -> None:
    tips = sns.load_dataset("tips")
    tips = tips.assign(tip_pct=lambda d: d["tip"] / d["total_bill"] * 100)

    g1 = sns.relplot(
        data=tips, kind="scatter",
        x="total_bill", y="tip", hue="sex",
        col="time", row="smoker", height=3, aspect=1.2,
    )
    g1.fig.suptitle("Bill vs tip, faceted by smoker (rows) and time (cols)", y=1.02)
    g1.savefig(OUT / "facet_relplot.png", dpi=130)

    g2 = sns.catplot(
        data=tips, kind="box",
        x="day", y="tip_pct", hue="sex",
        col="time", height=4, aspect=1.1,
        order=["Thur", "Fri", "Sat", "Sun"],
    )
    g2.fig.suptitle("Tip % by day, split by sex and shift", y=1.05)
    g2.savefig(OUT / "facet_catplot.png", dpi=130)

    iris = sns.load_dataset("iris")
    g3 = sns.pairplot(iris, hue="species", corner=True, height=2.2)
    g3.fig.suptitle("Iris pair plot", y=1.02)
    g3.savefig(OUT / "facet_pairplot.png", dpi=130)

    print(f"wrote charts to {OUT}/")


if __name__ == "__main__":
    main()
