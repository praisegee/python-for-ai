"""GroupBy, joins, reshape — the workhorse pandas patterns.

Run:
    uv run python 03-pandas/practicals/02_groupby_and_joins.py
"""

from __future__ import annotations

import numpy as np
import pandas as pd

rng = np.random.default_rng(seed=42)


def synth() -> tuple[pd.DataFrame, pd.DataFrame]:
    customers = pd.DataFrame({
        "customer_id": [1, 2, 3, 4],
        "region": ["EU", "EU", "NA", "AF"],
    })
    n = 50
    orders = pd.DataFrame({
        "order_id": np.arange(1, n + 1),
        "customer_id": rng.choice([1, 2, 3, 4], size=n),
        "amount": rng.uniform(10, 500, size=n).round(2),
        "category": rng.choice(["A", "B", "C"], size=n),
    })
    return customers, orders


def groupby_demo(orders: pd.DataFrame) -> None:
    print("--- groupby + agg ---")
    summary = (
        orders
        .groupby("category", as_index=False)
        .agg(
            n=("order_id", "count"),
            total=("amount", "sum"),
            mean=("amount", "mean"),
            big_orders=("amount", lambda s: (s > 200).sum()),
        )
        .sort_values("total", ascending=False)
    )
    print(summary)

    print("\n--- groupby + transform (same shape as input) ---")
    orders = orders.assign(
        category_mean=lambda d: d.groupby("category")["amount"].transform("mean"),
        pct_of_cat=lambda d: d["amount"] / d["category_mean"],
    )
    print(orders.head())


def join_demo(customers: pd.DataFrame, orders: pd.DataFrame) -> None:
    print("\n--- merge with validate (catches data-quality bugs) ---")
    joined = pd.merge(
        orders, customers, how="left", on="customer_id", validate="many_to_one",
    )
    by_region = (
        joined.groupby("region", as_index=False)
        .agg(revenue=("amount", "sum"), orders=("order_id", "count"))
        .sort_values("revenue", ascending=False)
    )
    print(by_region)


def pivot_demo(orders: pd.DataFrame) -> None:
    print("\n--- pivot_table (long -> wide) ---")
    p = pd.pivot_table(
        orders, index="customer_id", columns="category",
        values="amount", aggfunc="sum", fill_value=0,
    )
    print(p)

    print("\n--- melt (wide -> long) ---")
    long = p.reset_index().melt(id_vars="customer_id", var_name="category", value_name="total")
    print(long.head())


if __name__ == "__main__":
    customers, orders = synth()
    groupby_demo(orders)
    join_demo(customers, orders)
    pivot_demo(orders)
