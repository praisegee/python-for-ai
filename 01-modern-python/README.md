# Modern Python and the Standard Library

This module is the foundation. Every other module assumes you can read and write Python that looks like it was written this decade — typed, dataclassed, pathlib-clean, with sensible error handling and a real packaging story.

If your Python looks like:

```python
result = []
for i in range(len(items)):
    if items[i] > 0:
        result.append(items[i] * 2)
```

…we have work to do. By the end of this module you will write:

```python
result = [x * 2 for x in items if x > 0]
```

and know exactly when *not* to.

## Section 0 — Tooling first: `uv`

You cannot do modern Python without a modern toolchain. The Python ecosystem accumulated `pip`, `virtualenv`, `pyenv`, `pip-tools`, `pipx`, `poetry`, `hatch`, `setuptools` over 20 years and they don't always agree. **uv** collapses them into one binary.

### What uv is

`uv` (from Astral, the people who built `ruff`) is a Python package manager and project manager written in Rust. It does:

- **Python installs.** `uv python install 3.12` downloads a portable CPython into `~/.local/share/uv/python/`. No more `pyenv`.
- **Virtual environments.** `uv venv` creates `.venv` in 100ms.
- **Dependency resolution and locking.** `uv lock` produces a `uv.lock` with hashes — fully reproducible installs across machines.
- **Installation.** `uv sync` reads `pyproject.toml` + `uv.lock` and gets your venv to match. Often 10–100x faster than pip because it uses a global cache and parallel downloads.
- **Running scripts.** `uv run python script.py` executes inside the project venv without you having to `source .venv/bin/activate`.
- **Tool runner.** `uvx ruff check .` runs ruff in an ephemeral environment, like `pipx`.

### Why it matters for AI work

Data and ML projects have huge dependency trees (NumPy, PyTorch, TensorFlow, CUDA wheels) and incompatible version pins are the single biggest source of "works on my machine" pain. A locked, reproducible environment is not optional.

### Key commands

```bash
# Project setup
uv init my-project              # scaffolds pyproject.toml + .python-version
uv venv                         # makes .venv (uv sync does this implicitly)
uv sync                         # install everything from pyproject + lockfile
uv lock                         # regenerate the lockfile after manual edits

# Dependencies
uv add pandas                   # add a runtime dep
uv add --group dev pytest       # add to the dev group
uv remove pandas                # remove it
uv tree                         # show the resolved dep tree

# Running things
uv run python script.py         # run inside the venv
uv run pytest                   # any command, scoped to project deps
uv run --with rich python -c "import rich; rich.print({'ok': True})"
                                # temporary dep added just for this command

# Tooling without polluting the project
uvx ruff check .                # run a CLI tool in an isolated env
uvx --from "ruff==0.5.0" ruff check .   # pin the tool version

# Python versions
uv python install 3.12 3.13     # download both
uv python pin 3.12              # write to .python-version
```

### Mental model for uv

Think of three layers:

1. **Declarations** — `pyproject.toml`. What you *want*: `pandas>=2.2`.
2. **Lockfile** — `uv.lock`. What you *resolved to*: `pandas==2.2.1` with this exact hash, in a tree with every transitive dep pinned.
3. **Materialized environment** — `.venv/`. What is *actually installed* on disk.

`uv add` mutates layer 1 and updates 2 and 3. `uv lock` recomputes 2 from 1. `uv sync` rewrites 3 to match 2. Always commit `pyproject.toml` and `uv.lock`. Never commit `.venv/`.

### Why not pip + venv?

You can. But uv is faster, has a real lockfile, manages Python versions, and the syntax is uniform. The pip world equivalent is `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`, and "requirements.txt" is not a lockfile unless you add `pip-tools` or `pip-compile` on top.

## Section 1 — Modern syntax you should be using

### Type hints (the modern style)

Python 3.10+ lets you write:

```python
def average(xs: list[float]) -> float | None:
    if not xs:
        return None
    return sum(xs) / len(xs)
```

Not `List[float]` from `typing`. Not `Optional[float]`. The lowercase generics and the `|` union are first-class language syntax now.

You should also know:

```python
from typing import Literal, TypedDict, Protocol, Self, Annotated

Color = Literal["red", "green", "blue"]   # the only legal values

class UserDict(TypedDict):                 # dicts with known keys
    id: int
    name: str

class SupportsLen(Protocol):               # structural typing — no inheritance
    def __len__(self) -> int: ...

def n_items(c: SupportsLen) -> int:
    return len(c)

class Tree:
    def child(self) -> Self: ...           # the actual class, even when subclassed

Age = Annotated[int, "years"]              # attach metadata; used by FastAPI/Pydantic
```

These appear constantly in scikit-learn, FastAPI, and Pydantic codebases. Read them comfortably.

### Pattern matching

`match` / `case` (3.10+) is not a `switch`. It is structural decomposition:

```python
def handle(event: dict) -> str:
    match event:
        case {"type": "click", "x": x, "y": y}:
            return f"clicked at {x},{y}"
        case {"type": "key", "char": c} if c.isalpha():
            return f"letter {c}"
        case {"type": _}:
            return "unknown event"
        case _:
            return "not an event"
```

It binds variables, destructures, and supports guards. Use it for protocol/event dispatch; do not use it for two-branch logic — an `if` is clearer.

### Dataclasses

```python
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True, kw_only=True)
class Point:
    x: float
    y: float
    tags: list[str] = field(default_factory=list)
```

- `frozen=True` — immutable, hashable. Use for value objects.
- `slots=True` — fixed attribute set, ~20% less memory, faster attribute access.
- `kw_only=True` — call sites must use keyword arguments. Read better, refactor easier.
- `field(default_factory=...)` — required for mutable defaults. Never `tags: list = []`.

For dicts with strict types, use `TypedDict`. For runtime validation (API bodies, config files), use **Pydantic**. Dataclass is the cheap middle ground.

### f-strings

```python
name = "Ada"
score = 0.8123
print(f"{name=}, {score=:.2%}")     # name='Ada', score=81.23%
```

`{var=}` (3.8+) prints the variable name and value — used constantly for debugging.

### Comprehensions and generators

```python
squares = [x * x for x in range(10)]                  # list
unique = {w.lower() for w in words}                   # set
by_id = {u["id"]: u for u in users}                   # dict
total = sum(x * x for x in range(10_000_000))         # generator — no list built
```

**Rule:** if you only iterate once, write a generator. If you need indexing or len, build a list.

### Walrus operator

```python
while (chunk := stream.read(4096)):
    process(chunk)
```

Assign-and-test in one expression. Useful in loops and comprehensions; not a general-purpose tool.

### Generators and `yield`

```python
def chunks(seq, size):
    for i in range(0, len(seq), size):
        yield seq[i : i + size]
```

Lazy, memory-bounded iteration. The pattern underneath every streaming data pipeline. Also `yield from another_iterable` to delegate.

### Context managers

```python
from pathlib import Path
with Path("data.txt").open() as f:
    text = f.read()
```

Anything with paired setup/teardown belongs in a context manager. Build your own with `@contextlib.contextmanager`:

```python
from contextlib import contextmanager
import time

@contextmanager
def timer(label):
    t0 = time.perf_counter()
    yield
    print(f"{label}: {time.perf_counter() - t0:.3f}s")

with timer("load"):
    df = load_big_csv()
```

### Errors: EAFP, not LBYL

```python
# Pythonic: easier to ask forgiveness than permission
try:
    value = d[key]
except KeyError:
    value = default

# Not Pythonic: look before you leap (races, double lookup)
if key in d:
    value = d[key]
else:
    value = default
```

Use `try/except` with the narrowest possible exception class. Never bare `except:` — it swallows `KeyboardInterrupt`.

## Section 2 — Standard library tour

These are the modules you will actually use. Skim them all once, then come back when you need them.

### `pathlib` — replace `os.path`

```python
from pathlib import Path

p = Path("data") / "raw" / "users.csv"
p.exists(), p.is_file(), p.suffix, p.stem, p.parent
p.write_text("hello")
text = p.read_text()
for csv in Path("data").rglob("*.csv"):
    ...
```

Stop writing `os.path.join`. `Path / "x"` is the modern way.

### `collections` — better built-ins

```python
from collections import Counter, defaultdict, deque, namedtuple

Counter("mississippi").most_common(2)        # [('s', 4), ('i', 4)]

groups: dict[str, list[int]] = defaultdict(list)
for k, v in pairs:
    groups[k].append(v)

q = deque(maxlen=1000)                       # O(1) appends on both ends
```

`Counter` for histograms; `defaultdict` for grouping; `deque` for queues and bounded rolling windows.

### `itertools` — composable iteration

```python
from itertools import islice, chain, groupby, accumulate, product, combinations

first_10 = list(islice(some_iter, 10))
flat = list(chain.from_iterable(list_of_lists))
running_total = list(accumulate([1, 2, 3, 4]))  # [1, 3, 6, 10]
for key, group in groupby(sorted(items, key=k), key=k):
    ...
```

`groupby` requires sorted input — this is the #1 itertools bug.

### `functools` — function plumbing

```python
from functools import lru_cache, cache, partial, reduce, wraps

@cache                            # memoize a pure function (unbounded)
def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)

@lru_cache(maxsize=1024)          # bounded version
def hot(x): ...

double = partial(multiply, 2)     # fix the first argument
total = reduce(lambda a, b: a + b, xs, 0)
```

`@cache` is the cleanest way to memoize. `partial` for adapting functions to APIs that expect a different signature.

Use `@wraps` when writing decorators so `func.__name__` and docstrings survive.

### `datetime` and `zoneinfo`

```python
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

now = datetime.now(tz=ZoneInfo("Africa/Lagos"))
utc = now.astimezone(timezone.utc)
later = now + timedelta(hours=3)
```

**Rule:** every datetime in your system is timezone-aware. Naive datetimes are a recurring source of bugs. `zoneinfo` (3.9+) replaced `pytz`.

### `json`, `csv`, `tomllib`

```python
import json, csv, tomllib
from pathlib import Path

cfg = tomllib.loads(Path("pyproject.toml").read_text())   # 3.11+
data = json.loads(some_string)
json.dumps(obj, indent=2, default=str)                    # default=str handles datetimes
with Path("rows.csv").open() as f:
    for row in csv.DictReader(f):
        ...
```

For real data work, you'll use pandas. For small configs and APIs, the stdlib is enough.

### `logging`

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)
log.info("started")
log.warning("retrying %s", url)
```

Three rules:

1. Never `print` in library code. Always `logging`.
2. Configure logging *once*, at the entrypoint. Libraries call `getLogger(__name__)`.
3. Use `%s` formatting, not f-strings, in log calls — the format string is only resolved if the level is enabled.

### `argparse` and the modern alternative

For a CLI:

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("--input", type=Path, required=True)
p.add_argument("--limit", type=int, default=100)
args = p.parse_args()
```

For nicer CLIs, `typer` (built on `click`, integrates with type hints) is the modern pick. Argparse stays in the stdlib; use it when you can't add deps.

### `subprocess`

```python
import subprocess

result = subprocess.run(
    ["git", "log", "-1", "--format=%H"],
    capture_output=True, text=True, check=True,
)
print(result.stdout.strip())
```

`check=True` raises on non-zero exit. `text=True` decodes stdout/stderr. Never pass strings to `shell=True` with user input — that is command injection.

### `dataclasses`, `enum`, `decimal`, `uuid`

```python
from enum import Enum, auto
class Status(Enum):
    PENDING = auto()
    DONE = auto()

from decimal import Decimal
price = Decimal("19.99")          # don't use float for money

from uuid import uuid4
request_id = uuid4()
```

### `concurrent.futures` and `asyncio`

For parallelism without thinking too hard:

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=8) as ex:
    results = list(ex.map(fetch_url, urls))
```

- `ThreadPoolExecutor` — I/O-bound work (network, disk).
- `ProcessPoolExecutor` — CPU-bound pure-Python work (sidesteps the GIL).
- `asyncio` — many concurrent I/O operations on one thread (FastAPI uses this).

Asyncio essentials:

```python
import asyncio, httpx

async def fetch(client, url):
    r = await client.get(url)
    return r.status_code

async def main():
    async with httpx.AsyncClient() as client:
        codes = await asyncio.gather(*[fetch(client, u) for u in urls])
    print(codes)

asyncio.run(main())
```

`asyncio.gather` runs coroutines concurrently. Don't `await` inside a list comprehension you also iterate — that's serial.

### `pytest` (third-party, but essential)

Not stdlib, but the de facto test runner. The pattern is dead simple:

```python
# test_math.py
def add(a, b): return a + b

def test_add():
    assert add(2, 3) == 5

import pytest
def test_div_by_zero():
    with pytest.raises(ZeroDivisionError):
        1 / 0
```

Run `uv run pytest`. Add `pytest` to your dev group.

## Section 3 — Things to unlearn

- `from x import *` — never. Be explicit.
- Mutable default arguments: `def f(items=[])` — the list is shared across calls. Use `None` and assign inside.
- `os.path.join` — use `pathlib`.
- String formatting with `%` or `.format()` — use f-strings.
- Manually opening files: always `with open(...) as f:`.
- `dict.keys()` in `for k in d.keys()` — just `for k in d`.
- Catching `Exception` to hide bugs.
- `print()` debugging in non-trivial code — use `logging` or a debugger (`breakpoint()`).
- `lambda` saved to a variable: `f = lambda x: x + 1`. Just `def f(x): return x + 1`.

## Problem-solving framing

For any Python task:

1. **What is the input, what is the output?** Write the function signature with types first. Half the time the type signature alone resolves the design.
2. **Is there a stdlib tool for this?** 80% of the time, yes. `itertools`, `collections`, `pathlib`, `functools`, `datetime`. Reach for those before pip.
3. **Vectorize or iterate?** For numerical work, vectorize with NumPy/pandas. For everything else, a clear loop or comprehension beats clever one-liners.
4. **How will this fail?** What inputs break it? Empty? Negative? Unicode? Huge? Write that test before the code.
5. **Read it aloud.** If a teammate would ask "what is this doing?", rewrite it.

## Self-tests

You should be able to:

- Set up a new project with uv (`uv init`, add deps, lock, sync, run) without looking up commands.
- Explain the difference between `pyproject.toml`, `uv.lock`, and `.venv/`.
- Write a function whose signature uses `list[int]`, `str | None`, `Literal[...]`, and `Self`.
- Refactor a `for`-loop into a comprehension when appropriate, and explain when not to.
- Replace `os.path` code with `pathlib`.
- Use `dataclass(frozen=True, slots=True)` and explain when you'd prefer Pydantic.
- Write a `@contextmanager` that times a block of code.
- Configure `logging` once at an entrypoint and use `getLogger(__name__)` in modules.
- Make 100 concurrent HTTP requests with `asyncio.gather`.

## Practicals

1. `01_typing_and_dataclasses.py` — types, dataclasses, Protocols, Literal, TypedDict.
2. `02_stdlib_tour.py` — pathlib, collections, itertools, functools demos.
3. `03_async_io.py` — concurrent HTTP requests with asyncio + httpx.
4. `04_uv_workflow.md` — reference cheat-sheet for the uv commands you'll use weekly.

## Resources

- Official Python tutorial (3.12): https://docs.python.org/3/tutorial/
- uv docs: https://docs.astral.sh/uv/
- "Fluent Python", 2nd ed. (Luciano Ramalho) — the deep book on idiomatic Python.
- "Architecture Patterns with Python" (Percival & Gregory) — how to structure non-trivial apps.
- `python -m this` — read it. The Zen of Python is a real design guide, not a joke.
- David Beazley's PyCon talks on generators, asyncio, and concurrency — searchable on YouTube.
