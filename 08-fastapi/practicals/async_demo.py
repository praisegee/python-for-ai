"""Demonstrate async concurrency in FastAPI.

The /async endpoint sleeps via asyncio.sleep — the event loop is free during
the wait, so 50 concurrent calls finish in ~1 second.

The /sync endpoint sleeps via time.sleep — blocks one thread of the threadpool
per call, so 50 concurrent calls take ~50/threadpool_size seconds.

Run (from repo root):
    uv run uvicorn --app-dir 08-fastapi/practicals async_demo:app --reload

Then in another shell:
    uv run python 08-fastapi/practicals/async_demo.py --client
"""

from __future__ import annotations

import asyncio
import sys
import time

from fastapi import FastAPI

app = FastAPI()


@app.get("/async")
async def async_endpoint() -> dict[str, str]:
    await asyncio.sleep(1.0)
    return {"kind": "async"}


@app.get("/sync")
def sync_endpoint() -> dict[str, str]:
    time.sleep(1.0)               # blocks a threadpool worker
    return {"kind": "sync"}


# --- the client side: run this as a script ---

async def client_main() -> None:
    import httpx
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as c:
        for path in ("/async", "/sync"):
            t0 = time.perf_counter()
            results = await asyncio.gather(*(c.get(path) for _ in range(50)))
            elapsed = time.perf_counter() - t0
            ok = sum(r.status_code == 200 for r in results)
            print(f"{path:7s}: {ok}/50 ok in {elapsed:.2f}s")


if __name__ == "__main__":
    if "--client" in sys.argv:
        asyncio.run(client_main())
    else:
        print("This is the FastAPI app. Run it with `uv run uvicorn ...`")
        print("Then run with --client to see the latency difference.")
