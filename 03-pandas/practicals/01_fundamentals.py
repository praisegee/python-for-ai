"""Pandas fundamentals — Series, DataFrame, indexing, dtypes.

Run:
    uv run python 03-pandas/practicals/01_fundamentals.py
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def series_basics() -> None:
    print("--- Series ---")
    s = pd.Series([10, 20, 30], index=["a", "b", "c"], name="counts")
    print(s)
    print("by label  :", s["b"])
    print("by pos    :", s.iloc[1])
    print("aligned add:")
    other = pd.Series([1, 2, 3], index=["b", "c", "d"])
    print(s + other)            # NaN at 'a' and 'd' — alignment by index


def dataframe_basics() -> None:
    print("\n--- DataFrame ---")
    df = pd.DataFrame({
        "name": ["Ada", "Linus", "Grace", "Alan"],
        "age": [36, 54, 42, 41],
        "city": ["London", "Helsinki", "NY", "London"],
    })
    print(df)
    print("dtypes:\n", df.dtypes)
    print("shape :", df.shape)
    print("\nfilter via .loc:")
    print(df.loc[df["age"] > 40, ["name", "age"]])


def indexing_rules() -> None:
    print("\n--- .loc vs .iloc ---")
    df = pd.DataFrame(
        {"a": [10, 20, 30], "b": [100, 200, 300]},
        index=["x", "y", "z"],
    )
    print(df)
    print(".loc['y']     :\n", df.loc["y"])
    print(".iloc[1]      :\n", df.iloc[1])
    print(".loc['x':'y'] (label, INCLUSIVE end):\n", df.loc["x":"y"])
    print(".iloc[0:2]    (position, exclusive end):\n", df.iloc[0:2])


def dtype_discipline() -> None:
    print("\n--- dtype discipline ---")
    df = pd.DataFrame({
        "id": [1, 2, 3],
        "country": ["NG", "NG", "GB"],
        "joined": ["2024-01-01", "2024-02-01", "2024-03-01"],
    })
    print("before:\n", df.dtypes)
    df["country"] = df["country"].astype("category")
    df["joined"] = pd.to_datetime(df["joined"])
    df["id"] = df["id"].astype("int32")
    print("after :\n", df.dtypes)
    print("memory (KB):", df.memory_usage(deep=True).sum() / 1024)


def missing_data() -> None:
    print("\n--- missing data ---")
    df = pd.DataFrame({"x": [1.0, np.nan, 3.0], "y": [None, "b", "c"]})
    print(df)
    print("isna:\n", df.isna())
    print("fillna(0):\n", df.fillna({"x": 0, "y": "missing"}))


if __name__ == "__main__":
    series_basics()
    dataframe_basics()
    indexing_rules()
    dtype_discipline()
    missing_data()
