"""CRUD API with SQLModel + SQLite, using a Depends() for the session.

Run (from repo root):
    uv run uvicorn --app-dir 08-fastapi/practicals crud_api:app --reload
"""

from __future__ import annotations

from collections.abc import Iterator

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select

DB_URL = "sqlite:///./crud_api.db"
engine = create_engine(DB_URL, connect_args={"check_same_thread": False})


class TodoBase(SQLModel):
    title: str = Field(min_length=1, max_length=120)
    done: bool = False


class Todo(TodoBase, table=True):
    id: int | None = Field(default=None, primary_key=True)


class TodoCreate(TodoBase):
    pass


class TodoPatch(SQLModel):
    title: str | None = None
    done: bool | None = None


app = FastAPI(title="CRUD demo")


@app.on_event("startup")
def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


@app.post("/todos", response_model=Todo, status_code=201)
def create_todo(body: TodoCreate, session: Session = Depends(get_session)) -> Todo:
    todo = Todo.model_validate(body)
    session.add(todo); session.commit(); session.refresh(todo)
    return todo


@app.get("/todos", response_model=list[Todo])
def list_todos(
    done: bool | None = None,
    limit: int = Query(50, ge=1, le=200),
    session: Session = Depends(get_session),
) -> list[Todo]:
    q = select(Todo)
    if done is not None:
        q = q.where(Todo.done == done)
    q = q.limit(limit)
    return list(session.exec(q))


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int, session: Session = Depends(get_session)) -> Todo:
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(404, "todo not found")
    return todo


@app.patch("/todos/{todo_id}", response_model=Todo)
def patch_todo(
    todo_id: int, body: TodoPatch, session: Session = Depends(get_session),
) -> Todo:
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(404, "todo not found")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(todo, k, v)
    session.add(todo); session.commit(); session.refresh(todo)
    return todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int, session: Session = Depends(get_session)) -> None:
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(404, "todo not found")
    session.delete(todo); session.commit()
