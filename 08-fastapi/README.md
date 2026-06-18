# FastAPI — Deep Dive

## What it is and why it exists

FastAPI is a Python web framework for building HTTP APIs. It sits on top of two things:

- **Starlette** — an ASGI toolkit. Routing, requests, responses, websockets, background tasks, middleware.
- **Pydantic** — data validation and serialization using Python type hints.

FastAPI's contribution on top is:

1. Declarative request validation from type hints (via Pydantic).
2. A dependency-injection system based on function signatures.
3. Automatic OpenAPI schema generation, which gives you free interactive docs at `/docs`.

If you understand Starlette and Pydantic, you understand 90% of FastAPI.

## The low-level: how a request becomes a response

### 1. ASGI vs WSGI

The older Python web standard, **WSGI**, is synchronous: one function call per request, blocking. Flask and Django classic are WSGI. You can't `await` inside a WSGI handler.

**ASGI** (Asynchronous Server Gateway Interface) is the async successor. It defines a single async callable:

```python
async def app(scope, receive, send):
    ...
```

- `scope` — a dict describing the connection (HTTP method, path, headers, client, etc.).
- `receive` — an async function the app awaits to pull events (request body chunks, websocket messages).
- `send` — an async function the app awaits to push events back (response start, body chunks).

That's the entire ASGI protocol. Everything else — Starlette, FastAPI, your routes — is sugar over this three-argument callable.

### 2. The server: Uvicorn

You don't run `app` directly. **Uvicorn** is an ASGI server built on `uvloop` (a libuv-backed event loop) and `httptools` (an HTTP parser). When you do:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Uvicorn:

1. Opens a TCP socket on port 8000.
2. For each incoming TCP connection, parses HTTP, builds a `scope` dict, and spawns an asyncio task that calls `await app(scope, receive, send)`.
3. Uses the event loop to multiplex thousands of these tasks on a single OS thread.

That last point is the whole concurrency story: **one OS thread, many in-flight requests, switching whenever a request awaits something (DB, HTTP, sleep).**

### 3. Inside FastAPI: routing and the handler

When a request arrives, FastAPI's router does:

1. **Match the path** against compiled route patterns.
2. **Resolve dependencies** — for each parameter in your function signature, decide if it comes from path, query, body, header, cookie, or another dependency callable. Pydantic validates each one.
3. **Call the handler.** If your handler is `async def`, FastAPI awaits it directly. If it is plain `def`, FastAPI runs it in a thread pool (`anyio`'s pool, default ~40 workers) so the event loop stays free.
4. **Serialize the return value** via Pydantic into JSON (or the response class you specified).
5. Build the response and call `send` back through ASGI.

This is why mixing `async def` and `def` works transparently — FastAPI just dispatches differently.

### 4. How "multiple requests" actually scales

There are two axes:

- **Concurrency (single process)** — `async def` handlers that `await` I/O let the event loop service other requests during the wait. A single Uvicorn process can hold thousands of slow connections at once.
- **Parallelism (multiple processes)** — Python's GIL means one process uses one CPU core for Python bytecode. To use multiple cores, run multiple workers:

```bash
uvicorn main:app --workers 4
# or in production
gunicorn main:app -k uvicorn.workers.UvicornWorker -w 4
```

Each worker is a separate process with its own event loop. A reverse proxy (nginx) or Gunicorn distributes incoming connections across them.

**Rule of thumb:** workers = `(2 * cores) + 1` for mixed workloads, fewer if your handlers are mostly async I/O.

**Trap:** any blocking call inside an `async def` handler (e.g., `time.sleep`, a synchronous DB driver, CPU-heavy NumPy) stalls the entire event loop and blocks every other in-flight request on that worker. If you must do CPU work, use `await asyncio.to_thread(...)` or a background queue.

### 5. The Pydantic validation pipeline

Pydantic v2 is written in Rust (the `pydantic-core` crate). When you define:

```python
class Item(BaseModel):
    name: str
    price: float
```

Pydantic compiles a validator at class-definition time. At request time, the JSON body is parsed once and the validator walks the schema in Rust, raising structured errors. This is why FastAPI is fast at validation — it's not Python looping over fields.

## Dependency injection

FastAPI's DI system uses function signatures. Anything in your handler signature is "asked for":

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/users/{user_id}")
def read_user(user_id: int, db = Depends(get_db)):
    ...
```

- `user_id` comes from the path (type-hinted as `int`, validated/coerced).
- `db` is resolved by calling `get_db()` — a generator dependency that handles teardown.

Dependencies are resolved per request, cached for the lifetime of a request (so calling `Depends(get_db)` ten times reuses the same session), and can themselves have dependencies. This is the cleanest way to model auth, DB sessions, and config in FastAPI.

## Project structure that scales

For anything beyond a single file:

```
app/
  main.py              # FastAPI() instance + middleware + include_router
  api/
    deps.py            # shared Depends (db, current_user, settings)
    v1/
      routers/
        users.py
        items.py
      __init__.py      # api_router = APIRouter(); api_router.include_router(...)
  core/
    config.py          # Settings(BaseSettings) — env vars
    security.py        # password hashing, JWT
  models/              # SQLModel / SQLAlchemy ORM models
  schemas/             # Pydantic request/response models (separate from ORM)
  services/            # business logic — no FastAPI imports here
  db/
    session.py
tests/
```

**Why separate `schemas/` and `models/`?** ORM models leak DB concerns (lazy loading, relationships). Request/response should be plain Pydantic. Translating between them is a small cost that prevents large bugs.

## Best practices

- **Type everything.** Untyped params silently become optional query strings.
- **Use response models.** `@app.get("/items/{id}", response_model=ItemPublic)` strips fields the client should never see (e.g., password hashes). It's a security boundary, not just documentation.
- **Validate at the edge, trust internally.** Once a Pydantic model is built, downstream functions take the model, not raw dicts.
- **No business logic in routers.** Routers do: parse, call service, return. Move logic to `services/`.
- **Settings from environment.** `pydantic-settings.BaseSettings` is the right tool. Never hardcode secrets.
- **Async all-the-way or sync all-the-way.** A sync DB call inside an async handler is the most common cause of bad latency in FastAPI apps.
- **Test with `httpx.AsyncClient(app=app)`** — no real network needed.
- **Errors:** raise `HTTPException`. For domain errors, define your own exception classes and register an exception handler.
- **Pagination, filtering, sorting** — design these into your list endpoints from day one. Adding later is painful.
- **Versioning** — mount routers under `/api/v1`. The day you need `/v2`, you'll be glad.
- **CORS:** add `CORSMiddleware` explicitly. Default is no cross-origin access.
- **Observability:** structured logs (one JSON line per request), Prometheus metrics, OpenTelemetry traces. Add these before you need them.

## Production deployment skeleton

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
CMD ["gunicorn", "app.main:app", "-k", "uvicorn.workers.UvicornWorker", \
     "-w", "4", "-b", "0.0.0.0:8000", "--access-logfile", "-"]
```

Put nginx (or a managed L7 proxy) in front for TLS termination, request limits, and static assets.

## Problem-solving framing for FastAPI tasks

When asked "design an API for X":

1. **Resources first.** What nouns does the client care about? Each becomes a router.
2. **Verbs come from HTTP.** GET (read), POST (create), PATCH (partial update), PUT (replace), DELETE.
3. **Sketch the response shape before writing code.** It forces you to think about what the client actually needs.
4. **Auth is a concern, not a feature.** Decide once (JWT? session cookie? OAuth?) and put it in a dependency.
5. **What can fail, and what does the client see?** 400 (client bug), 401 (no auth), 403 (auth but not allowed), 404 (gone), 409 (conflict), 422 (validation), 500 (server bug). Don't return 500 for things the client did wrong.

## Self-tests

You should be able to:

- Explain what ASGI is and why FastAPI couldn't exist on WSGI.
- Describe what Uvicorn does that FastAPI does not.
- Explain why a `time.sleep(5)` inside an `async def` handler will tank throughput.
- Write a dependency that yields a DB session and closes it after the request.
- Decide between `async def` and `def` for a given handler.
- Sketch the file layout for a 10-router app without thinking.

## Practicals

> Filenames are letters-only (no leading digits) so they import as Python modules.
> Run them with `--app-dir`:
>
> `uv run uvicorn --app-dir 08-fastapi/practicals hello:app --reload`

1. `hello.py` — minimal app, path/query/body params.
2. `async_demo.py` — async vs sync handler concurrency, with a built-in load-test client.
3. `crud_api.py` — SQLModel + SQLite CRUD with dependency-injected sessions.
4. `ml_serving.py` — load the Titanic scikit-learn model and serve predictions.

## Resources

- Official docs: https://fastapi.tiangolo.com (this one is actually good — read top to bottom).
- Starlette docs: https://www.starlette.io
- Pydantic v2 docs: https://docs.pydantic.dev
- "Architecture Patterns with Python" (Percival & Gregory) — best book on structuring Python services.
- Talk: "How FastAPI works under the hood" — search YouTube; Sebastian Ramirez (creator) has several.
