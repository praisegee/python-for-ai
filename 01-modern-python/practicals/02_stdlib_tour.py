"""Tour of the standard-library tools you will use weekly.

Run:
    uv run python 01-modern-python/practicals/02_stdlib_tour.py
"""

from __future__ import annotations

import logging
import time
from collections import Counter, defaultdict, deque
from contextlib import contextmanager
from functools import cache, partial, reduce
from itertools import accumulate, chain, groupby, islice
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)


# --- pathlib ------------------------------------------------------------------

def pathlib_demo() -> None:
    p = Path(__file__).resolve()
    log.info("file=%s stem=%s suffix=%s parent=%s", p.name, p.stem, p.suffix, p.parent.name)


# --- collections --------------------------------------------------------------

def collections_demo() -> None:
    log.info("counter: %s", Counter("mississippi").most_common(2))

    groups: dict[str, list[int]] = defaultdict(list)
    for k, v in [("a", 1), ("b", 2), ("a", 3)]:
        groups[k].append(v)
    log.info("defaultdict: %s", dict(groups))

    window: deque[int] = deque(maxlen=3)
    for i in range(6):
        window.append(i)
    log.info("rolling window of last 3: %s", list(window))


# --- itertools ----------------------------------------------------------------

def itertools_demo() -> None:
    log.info("first 5 even squares: %s", list(islice((x * x for x in range(100) if x % 2 == 0), 5)))
    log.info("flatten: %s", list(chain.from_iterable([[1, 2], [3, 4], [5]])))
    log.info("running total: %s", list(accumulate([1, 2, 3, 4])))

    # groupby requires sorted input on the same key — this is the common trap.
    rows = [("fruit", "apple"), ("veg", "kale"), ("fruit", "pear"), ("veg", "okra")]
    rows.sort(key=lambda r: r[0])
    for key, group in groupby(rows, key=lambda r: r[0]):
        log.info("group %s -> %s", key, [g[1] for g in group])


# --- functools ----------------------------------------------------------------

@cache
def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)


def functools_demo() -> None:
    log.info("fib(35) = %s", fib(35))
    add = lambda a, b: a + b  # noqa: E731
    add_10 = partial(add, 10)
    log.info("partial: add_10(5) = %s", add_10(5))
    log.info("reduce sum: %s", reduce(add, range(1, 11), 0))


# --- contextmanager ----------------------------------------------------------

@contextmanager
def timer(label: str):
    t0 = time.perf_counter()
    try:
        yield
    finally:
        log.info("%s: %.4fs", label, time.perf_counter() - t0)


def timer_demo() -> None:
    with timer("sum 1M ints"):
        _ = sum(range(1_000_000))


if __name__ == "__main__":
    pathlib_demo()
    collections_demo()
    itertools_demo()
    functools_demo()
    timer_demo()
