# NumPy — The Numeric Foundation

Every other scientific Python library — pandas, scikit-learn, TensorFlow, Matplotlib — stands on NumPy. If your NumPy is shaky, your everything-else will be shaky.

## What NumPy gives you that lists don't

A Python `list` is an array of pointers to Python objects. Iterating costs a Python-level function dispatch per element. A million-element list squared in a `for` loop takes ~100ms.

A NumPy `ndarray` is one contiguous block of memory storing fixed-width values (e.g., 8 bytes per `float64`). Operations are dispatched to compiled C/Fortran loops (BLAS, LAPACK). A million-element array squared takes <1ms.

The slogan: **NumPy is fast because the loops are in C and the memory is contiguous.**

## Anatomy of an ndarray

An array has five things worth knowing:

```python
import numpy as np
a = np.arange(12).reshape(3, 4)

a.shape    # (3, 4)
a.ndim     # 2
a.dtype    # dtype('int64')
a.strides  # (32, 8) — bytes to step in each dimension
a.itemsize # 8
```

- **shape** — number of elements along each axis.
- **dtype** — the C type of each element. `float64`, `float32`, `int64`, `bool`, `complex128`, etc.
- **strides** — how many bytes to jump in memory to move one step along each axis. This is what makes reshape and transpose free (no data is copied; only strides change).
- **C-order vs F-order** — `a.flags['C_CONTIGUOUS']` tells you the layout. Most NumPy is C-order (row-major). It matters for performance and for interop with TF/PyTorch.

### Views vs copies (the trap)

Slicing returns a **view** — same memory, different strides:

```python
a = np.arange(10)
b = a[2:5]
b[0] = 99
a    # array([0, 1, 99, 3, 4, 5, 6, 7, 8, 9])  ← mutated a
```

Fancy indexing returns a **copy**:

```python
b = a[[2, 3, 4]]
b[0] = 99
a    # unchanged
```

If you don't know which one you have, `a.base` tells you (`None` means it owns its data).

## Vectorization

Replace this:

```python
out = []
for x in data:
    out.append(x * 2 + 1)
```

with this:

```python
out = data * 2 + 1     # 100x faster on large arrays
```

The rule: if you find yourself writing `for` over array elements, you are doing it wrong. Express the operation as arithmetic on whole arrays.

## Broadcasting

The single most powerful idea in NumPy. Two arrays with different shapes can interact if their shapes are *compatible*: align from the right, and each dimension must be equal, or one of them must be 1.

```python
a = np.ones((3, 4))           # shape (3, 4)
b = np.array([10, 20, 30, 40])# shape (4,)
a + b                          # shape (3, 4) — b is broadcast across rows

c = np.array([[1], [2], [3]]) # shape (3, 1)
a * c                          # shape (3, 4) — c is broadcast across cols
```

This is how you write outer products, distance matrices, batched operations, and most ML preprocessing without explicit loops:

```python
# Pairwise squared distances between N points in D dims, vectorized:
X = np.random.rand(100, 5)            # (N, D)
sq = ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1)   # (N, N)
```

## Axis operations

Almost every aggregator (`sum`, `mean`, `max`, `argmax`, `std`) takes `axis`. **Axis 0 collapses rows; axis 1 collapses columns.** A trick that finally makes this stick: `axis=k` *removes* dimension k from the output.

```python
a = np.arange(12).reshape(3, 4)
a.sum()            # 66 — scalar
a.sum(axis=0)      # shape (4,) — sum down columns
a.sum(axis=1)      # shape (3,) — sum across rows
a.sum(axis=1, keepdims=True)   # shape (3, 1) — keep the axis for broadcasting
```

`keepdims=True` is the unsung hero of clean vectorized code.

## Indexing rules to internalize

```python
a = np.arange(24).reshape(4, 6)

# Basic slicing — produces a view.
a[1:3, 2:5]

# Integer arrays — fancy indexing, produces a copy.
a[[0, 2, 3], [1, 4, 5]]   # picks (0,1), (2,4), (3,5)

# Boolean mask — also a copy.
a[a > 10]                 # 1-D array of all elements > 10

# np.where — vectorized if/else.
np.where(a > 10, a, 0)    # same shape, zeros where condition is false
```

## Random numbers — use the Generator API

The old `np.random.rand`, `np.random.seed` global API is legacy. Use:

```python
rng = np.random.default_rng(seed=42)
rng.normal(size=(3, 4))
rng.choice(10, size=5, replace=False)
rng.shuffle(arr)
```

Per-test or per-module RNGs make experiments reproducible.

## Linear algebra essentials

```python
np.dot(A, B)        # or A @ B  — matrix multiply
np.linalg.inv(M)    # inverse (use linalg.solve when possible)
np.linalg.solve(A, b)              # solve Ax = b without inverting A
np.linalg.eig(M)
np.linalg.svd(M)
np.linalg.norm(v)
```

**Tip:** prefer `solve` over `inv` for numerical stability. `inv` is almost never the right call.

## Memory and performance

- Use the smallest dtype that works (`float32` for ML, `int8` for masks). NumPy defaults to `int64`/`float64` which doubles memory for no reason in ML pipelines.
- `np.zeros`, `np.ones`, `np.empty` allocate fresh memory. `np.empty` skips zeroing — only use when you'll immediately fill it.
- `out=` argument writes results in-place: `np.add(a, b, out=a)`.
- `astype()` always copies unless `copy=False` and dtypes match.
- For huge data, consider `np.memmap` to read from disk as if it were memory.

## Common pitfalls

1. **Confusing axis 0 and axis 1.** Sanity-check with `keepdims=True` and look at the shape.
2. **Modifying a view thinking it's a copy** (or vice versa). When in doubt, `.copy()`.
3. **Dtype overflow.** `np.int8(127) + 1 == -128`. Silent. Use a wider dtype.
4. **`==` with floats.** Use `np.isclose(a, b)` for equality with tolerance.
5. **Calling `.tolist()` for performance reasons** — you just gave up vectorization.
6. **Looping with `for i in range(len(a))`** — almost always replaceable with a vectorized op.

## Problem-solving framing for NumPy

When you see a numeric problem, ask in order:

1. **What is the output shape?** Write it down. `(N,)`, `(N, D)`, `(N, N)`.
2. **What is the input shape?** Same.
3. **Can I express this as element-wise arithmetic plus a reduction?** If yes, you are done.
4. **Do I need to broadcast?** Add a `None` axis (`x[:, None]`) until shapes align.
5. **Can I reshape to make broadcasting natural?** Often yes.
6. **Only if all of the above fail**, reach for `np.vectorize` (still slow), `np.frompyfunc`, or — last resort — a Python loop.

## Self-tests

- Take a `(1000, 50)` matrix and z-score every column (subtract mean, divide by std), in one expression.
- Given two arrays of shapes `(N, D)` and `(M, D)`, produce the `(N, M)` pairwise Euclidean distance matrix without any Python loops.
- Without looking it up, write the `keepdims=True` version of normalizing each row to sum to 1.
- Explain when slicing returns a view and when it returns a copy.
- Convert a `(H, W, 3)` uint8 image array to grayscale via the dot product `[0.299, 0.587, 0.114]`.

## Practicals

1. `01_fundamentals.py` — array creation, dtypes, shape, reshape, views vs copies.
2. `02_broadcasting_and_axes.py` — broadcasting examples + axis discipline.
3. `03_problems.py` — pairwise distances, image grayscale, vectorized z-score.

## Resources

- Official docs: https://numpy.org/doc/stable/
- "From Python to NumPy" (Nicolas Rougier, free online) — small, brilliant book.
- "Python Data Science Handbook" (Jake VanderPlas) — chapters 2–3 are pure NumPy.
- Talk: Jake VanderPlas, "Losing your loops: fast numerical computing with NumPy" — PyCon 2015. Still the best explanation of vectorization.
