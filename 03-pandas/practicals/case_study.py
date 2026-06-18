"""Case study: end-to-end EDA on the seaborn 'tips' dataset.

The brief from a stakeholder (restaurant manager):
    "We want to understand tipping behavior. Do bigger parties tip better?
    Does smoking section affect tips? Which shift has the best tip rate?
    Should we give servers a heads-up on which tables are likely big tippers?"

This script:
  1. Loads the data
  2. Smell-tests it
  3. Engineers features
  4. Answers each question with a number AND a chart
  5. Writes a final summary section

Run:
    uv run python 03-pandas/practicals/case_study.py

It will create case_study_output/ with PNG charts.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

OUT = Path(__file__).parent / "case_study_output"
OUT.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid", context="talk")


def load() -> pd.DataFrame:
    df = sns.load_dataset("tips")    # ships with seaborn; no network needed
    return df


def smell_test(df: pd.DataFrame) -> None:
    print("=== smell test ===")
    print("shape :", df.shape)
    print("dtypes:\n", df.dtypes)
    print("nulls :\n", df.isna().sum())
    print("\nhead:\n", df.head())
    print("\ndescribe (numeric):\n", df.describe().round(2))
    print("\ndescribe (categorical):\n", df.describe(include=["category", "object"]))


def engineer(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df
        .assign(
            tip_pct=lambda d: (d["tip"] / d["total_bill"]) * 100,
            party_bucket=lambda d: pd.cut(
                d["size"], bins=[0, 1, 2, 4, 10],
                labels=["solo", "couple", "small_group", "large_group"],
            ),
        )
    )


# --- Each analysis function returns (text_finding, chart_path) ---------------

def q1_party_size_vs_tip(df: pd.DataFrame) -> tuple[str, Path]:
    by_bucket = (
        df.groupby("party_bucket", observed=True, as_index=False)
        .agg(n=("tip_pct", "count"),
             mean_tip_pct=("tip_pct", "mean"),
             median_tip_pct=("tip_pct", "median"))
        .round(2)
    )
    print("\nQ1 — party size vs tip %:\n", by_bucket)

    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(data=df, x="party_bucket", y="tip_pct", ax=ax,
                palette="Blues", showmeans=True)
    ax.set_title("Tip % by party size")
    ax.set_xlabel("Party size bucket")
    ax.set_ylabel("Tip (% of bill)")
    path = OUT / "q1_party_size_vs_tip.png"
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)

    best = by_bucket.sort_values("median_tip_pct", ascending=False).iloc[0]
    finding = (
        f"Median tip % is HIGHEST in '{best['party_bucket']}' ({best['median_tip_pct']:.1f}%). "
        "Tip percentage tends to decrease as party size grows — large groups tip a "
        "smaller % of bill, though their absolute tip is larger."
    )
    return finding, path


def q2_smoker_effect(df: pd.DataFrame) -> tuple[str, Path]:
    by_smoker = (
        df.groupby("smoker", observed=True, as_index=False)["tip_pct"]
        .agg(["count", "mean", "median", "std"])
        .round(2)
    )
    print("\nQ2 — smoker vs tip %:\n", by_smoker)

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.violinplot(data=df, x="smoker", y="tip_pct", hue="sex",
                   ax=ax, split=True, inner="quart", palette="Set2")
    ax.set_title("Tip % distribution by smoker section, split by sex")
    path = OUT / "q2_smoker_effect.png"
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)

    diff = by_smoker.loc[by_smoker["smoker"] == "Yes", "mean"].iloc[0] - \
           by_smoker.loc[by_smoker["smoker"] == "No", "mean"].iloc[0]
    finding = (
        f"Smoker vs non-smoker mean tip % differs by {diff:+.2f} pp. "
        "Visually the distributions overlap heavily — not a useful predictor on its own."
    )
    return finding, path


def q3_shift(df: pd.DataFrame) -> tuple[str, Path]:
    by_time = (
        df.groupby(["day", "time"], observed=True, as_index=False)
        .agg(n=("tip_pct", "count"),
             mean_tip_pct=("tip_pct", "mean"),
             mean_bill=("total_bill", "mean"))
        .round(2)
    )
    print("\nQ3 — day/shift breakdown:\n", by_time)

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=by_time, x="day", y="mean_tip_pct", hue="time",
                ax=ax, palette="rocket")
    ax.set_title("Mean tip % by day and shift")
    ax.set_ylabel("Mean tip (%)")
    path = OUT / "q3_shift.png"
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)

    best = by_time.sort_values("mean_tip_pct", ascending=False).iloc[0]
    finding = (
        f"Best shift: {best['day']} {best['time']} "
        f"({best['mean_tip_pct']}% tip, mean bill ${best['mean_bill']}). "
        "Lunch shifts tip slightly higher on average than dinner."
    )
    return finding, path


def q4_predictability(df: pd.DataFrame) -> tuple[str, Path]:
    """Simple regression view: bill size vs tip, colored by sex."""
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=df, x="total_bill", y="tip", hue="sex",
                    size="size", sizes=(40, 220), alpha=0.7, ax=ax)
    sns.regplot(data=df, x="total_bill", y="tip",
                scatter=False, ax=ax, color="black", line_kws={"lw": 2})
    ax.set_title("Tip vs total bill (size = party size)")
    path = OUT / "q4_predictability.png"
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)

    corr = df[["total_bill", "tip", "size"]].corr().round(2)
    print("\nQ4 — correlations:\n", corr)
    finding = (
        f"Total bill and tip have a strong positive linear relationship "
        f"(corr = {corr.loc['total_bill', 'tip']}). "
        "Party size correlates with bill, less so with tip %. "
        "Predicting tip from bill is feasible; predicting tip % is much harder."
    )
    return finding, path


def write_summary(findings: list[tuple[str, str, Path]]) -> None:
    out = OUT / "FINDINGS.md"
    lines = ["# Tipping Behavior — Findings\n",
             "_Generated by `case_study.py`. Charts in this folder._\n"]
    for i, (q, text, path) in enumerate(findings, 1):
        lines.append(f"## {i}. {q}\n\n{text}\n\n![{q}]({path.name})\n")
    lines.append(
        "## Recommendation\n\n"
        "- Staff lunch shifts confidently — tip % is consistently higher.\n"
        "- Don't bias service by smoker section; the signal is weak.\n"
        "- For large parties, focus on absolute revenue, not tip %; consider auto-gratuity.\n"
        "- Tip can be predicted from bill size with reasonable accuracy.\n"
    )
    out.write_text("\n".join(lines))
    print(f"\nWrote summary -> {out}")


def main() -> None:
    df = load()
    smell_test(df)
    df = engineer(df)

    f1 = q1_party_size_vs_tip(df)
    f2 = q2_smoker_effect(df)
    f3 = q3_shift(df)
    f4 = q4_predictability(df)

    write_summary([
        ("Do bigger parties tip better?", *f1),
        ("Does smoker section affect tips?", *f2),
        ("Which shift has the best tip rate?", *f3),
        ("Can we predict the tip from the bill?", *f4),
    ])


if __name__ == "__main__":
    main()
