"""Broadcasting + axis discipline.

Run:
    uv run python 02-numpy/practicals/02_broadcasting_and_axes.py
"""

from __future__ import annotations

import numpy as np


def broadcasting_basics() -> None:
    print("--- broadcasting basics ---")
    a = np.ones((3, 4))
    row = np.array([10, 20, 30, 40])           # shape (4,)
    col = np.array([[100], [200], [300]])       # shape (3, 1)

    print("a + row:\n", a + row)               # broadcasts across rows
    print("a + col:\n", a + col)               # broadcasts across cols
    print("a + row + col:\n", a + row + col)


def axis_discipline() -> None:
    print("\n--- axis discipline ---")
    a = np.arange(12).reshape(3, 4).astype(float)
    print("a:\n", a)
    print("a.sum(axis=0) shape=(4,) -> sum down each column:", a.sum(axis=0))
    print("a.sum(axis=1) shape=(3,) -> sum across each row :", a.sum(axis=1))
    print("a.sum(axis=1, keepdims=True) shape=(3,1):\n", a.sum(axis=1, keepdims=True))


def row_normalize() -> None:
    print("\n--- row-normalize so each row sums to 1 ---")
    a = np.arange(1, 13).reshape(3, 4).astype(float)
    norm = a / a.sum(axis=1, keepdims=True)
    print("norm:\n", norm)
    print("row sums (should be 1):", norm.sum(axis=1))


def zscore_columns() -> None:
    print("\n--- z-score every column ---")
    rng = np.random.default_rng(42)
    X = rng.normal(loc=5.0, scale=2.0, size=(1000, 4))
    Z = (X - X.mean(axis=0, keepdims=True)) / X.std(axis=0, keepdims=True)
    print("means after z-score (~0):", Z.mean(axis=0).round(6))
    print("stds  after z-score (~1):", Z.std(axis=0).round(6))


if __name__ == "__main__":
    broadcasting_basics()
    axis_discipline()
    row_normalize()
    zscore_columns()
