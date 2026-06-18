"""Modern typing and dataclasses.

Run:
    uv run python 01-modern-python/practicals/01_typing_and_dataclasses.py
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Protocol, Self, TypedDict


# --- Modern type hints --------------------------------------------------------

def average(xs: list[float]) -> float | None:
    """Lowercase generics; `X | None` union; explicit Optional-shape."""
    if not xs:
        return None
    return sum(xs) / len(xs)


# Literal constrains accepted values; mypy/pyright will flag wrong ones.
Side = Literal["buy", "sell"]


def place_order(symbol: str, side: Side, qty: int) -> str:
    return f"{side.upper()} {qty} {symbol}"


# TypedDict for dicts with known keys (e.g., JSON API payloads).
class UserPayload(TypedDict):
    id: int
    name: str
    email: str


def greet(user: UserPayload) -> str:
    return f"Hi {user['name']} <{user['email']}>"


# Protocol — structural typing, no inheritance required.
class HasLen(Protocol):
    def __len__(self) -> int: ...


def size(thing: HasLen) -> int:
    return len(thing)


# --- Dataclasses --------------------------------------------------------------

@dataclass(frozen=True, slots=True, kw_only=True)
class Point:
    """Immutable, memory-efficient, keyword-only construction."""
    x: float
    y: float
    tags: list[str] = field(default_factory=list)

    def translate(self, dx: float, dy: float) -> Self:
        # `Self` always refers to the actual class, even when subclassed.
        return type(self)(x=self.x + dx, y=self.y + dy, tags=self.tags)


def demo() -> None:
    print("average:", average([1, 2, 3, 4]))
    print("order :", place_order("AAPL", "buy", 10))
    print("greet :", greet({"id": 1, "name": "Ada", "email": "ada@example.com"}))
    print("size  :", size([1, 2, 3]))

    p = Point(x=1.0, y=2.0, tags=["origin"])
    q = p.translate(3.0, 4.0)
    print("point :", p)
    print("moved :", q)

    # frozen=True means this raises:
    try:
        p.x = 99.0  # type: ignore[misc]
    except Exception as e:
        print("frozen :", type(e).__name__, e)


if __name__ == "__main__":
    demo()
