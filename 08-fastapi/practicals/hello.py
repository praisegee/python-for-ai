"""Minimal FastAPI app: path, query, and body parameters, plus auto docs.

Run (from repo root):
    uv run uvicorn --app-dir 08-fastapi/practicals hello:app --reload
Then open:
    http://127.0.0.1:8000/docs
"""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Hello FastAPI", version="0.1.0")


@app.get("/")
def root() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/items/{item_id}")
def get_item(item_id: int, detailed: bool = False) -> dict:
    """`item_id` comes from path; `detailed` from query string."""
    return {"item_id": item_id, "detailed": detailed}


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    price: float = Field(gt=0)
    tags: list[str] = Field(default_factory=list)


class ItemOut(ItemIn):
    id: int


@app.post("/items", response_model=ItemOut, status_code=201)
def create_item(item: ItemIn) -> ItemOut:
    """Pydantic validates the JSON body. `response_model` filters the output."""
    return ItemOut(id=42, **item.model_dump())
