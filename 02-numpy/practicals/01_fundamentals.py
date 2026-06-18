"""NumPy fundamentals — array creation, dtypes, shape, reshape, views vs copies.

Run:
    uv run python 02-numpy/practicals/01_fundamentals.py
"""

from __future__ import annotations

import numpy as np


def creation() -> None:
    print("--- creation ---")
    print("arange     :", np.arange(5))
    print("linspace   :", np.linspace(0, 1, 5))
    print("zeros      :", np.zeros((2, 3)))
    print("ones int32 :", np.ones((2, 3), dtype=np.int32))
    print("eye        :", np.eye(3))

    rng = np.random.default_rng(seed=42)
    print("normal     :\n", rng.normal(size=(2, 3)))


def shape_and_strides() -> None:
    print("\n--- shape / dtype / strides ---")
    a = np.arange(12).reshape(3, 4)
    print("a:\n", a)
    print("shape:", a.shape, "dtype:", a.dtype)
    print("strides:", a.strides, "itemsize:", a.itemsize)
    print("ndim:", a.ndim, "size:", a.size)
    print("C-contiguous:", a.flags["C_CONTIGUOUS"])


def reshape_is_free() -> None:
    print("\n--- reshape / transpose are views ---")
    a = np.arange(12)
    b = a.reshape(3, 4)
    print("b owns its data?", b.base is None)   # False — it's a view of a
    c = b.T
    print("c owns its data?", c.base is None)   # False — view of view
    print("c contiguous?", c.flags["C_CONTIGUOUS"])  # False — strides changed


def views_vs_copies() -> None:
    print("\n--- views vs copies ---")
    a = np.arange(10)

    # Slicing = view
    v = a[2:5]
    v[0] = 99
    print("after view edit, a =", a)

    a = np.arange(10)
    # Fancy indexing = copy
    c = a[[2, 3, 4]]
    c[0] = 99
    print("after fancy-index edit, a =", a)

    # Boolean mask = copy
    m = a[a > 5]
    m[0] = -1
    print("after mask edit, a =", a)


def dtype_overflow() -> None:
    print("\n--- dtype overflow (a real bug source) ---")
    x = np.int8(127)
    print("int8 127 + 1 =", x + np.int8(1))   # -128, no warning


if __name__ == "__main__":
    creation()
    shape_and_strides()
    reshape_is_free()
    views_vs_copies()
    dtype_overflow()
