"""Three real problems solved with NumPy. Each shows the loop vs vectorized
solutions side-by-side so you feel the speedup.

Run:
    uv run python 02-numpy/practicals/03_problems.py
"""

from __future__ import annotations

import time

import numpy as np


def time_it(label: str, fn):
    t0 = time.perf_counter()
    out = fn()
    print(f"{label:<30s} {time.perf_counter() - t0:.4f}s")
    return out


# --- Problem 1: pairwise Euclidean distance matrix ----------------------------

def pairwise_loop(X: np.ndarray) -> np.ndarray:
    N = X.shape[0]
    D = np.empty((N, N))
    for i in range(N):
        for j in range(N):
            D[i, j] = np.sqrt(((X[i] - X[j]) ** 2).sum())
    return D


def pairwise_vectorized(X: np.ndarray) -> np.ndarray:
    # X[:, None, :] has shape (N, 1, D); X[None, :, :] has shape (1, N, D).
    # Subtract -> (N, N, D); square + sum along last axis -> (N, N); sqrt.
    return np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(axis=-1))


# --- Problem 2: grayscale conversion -----------------------------------------

def to_gray(img: np.ndarray) -> np.ndarray:
    """img: (H, W, 3) uint8. Returns (H, W) uint8."""
    weights = np.array([0.299, 0.587, 0.114])
    return (img @ weights).astype(np.uint8)


# --- Problem 3: standardize columns ------------------------------------------

def zscore(X: np.ndarray) -> np.ndarray:
    return (X - X.mean(axis=0, keepdims=True)) / X.std(axis=0, keepdims=True)


def main() -> None:
    rng = np.random.default_rng(seed=0)

    print("=== pairwise distances (200 x 10) ===")
    X = rng.normal(size=(200, 10))
    D_loop = time_it("loop", lambda: pairwise_loop(X))
    D_vec = time_it("vectorized", lambda: pairwise_vectorized(X))
    print("max abs difference:", float(np.abs(D_loop - D_vec).max()))

    print("\n=== grayscale conversion (480 x 640 random image) ===")
    img = rng.integers(0, 255, size=(480, 640, 3), dtype=np.uint8)
    g = time_it("vectorized", lambda: to_gray(img))
    print("gray shape:", g.shape, "dtype:", g.dtype, "mean:", g.mean().round(2))

    print("\n=== column z-score (1_000_000 x 8) ===")
    big = rng.normal(loc=5, scale=2, size=(1_000_000, 8)).astype(np.float32)
    Z = time_it("zscore", lambda: zscore(big))
    print("col means (~0):", Z.mean(axis=0).round(5))
    print("col stds  (~1):", Z.std(axis=0).round(5))


if __name__ == "__main__":
    main()
