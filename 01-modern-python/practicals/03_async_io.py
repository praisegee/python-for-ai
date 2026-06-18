"""Concurrent I/O with asyncio + httpx.

The point: 50 HTTP requests, in parallel, on a single thread. Measure the
speedup vs serial.

Run:
    uv run python 01-modern-python/practicals/03_async_io.py
"""

from __future__ import annotations

import asyncio
import time

import httpx

URLS = [f"https://httpbin.org/delay/1?n={i}" for i in range(10)]


async def fetch(client: httpx.AsyncClient, url: str) -> int:
    r = await client.get(url, timeout=10.0)
    return r.status_code


async def fetch_all_concurrent(urls: list[str]) -> list[int]:
    async with httpx.AsyncClient() as client:
        return await asyncio.gather(*(fetch(client, u) for u in urls))


async def fetch_all_serial(urls: list[str]) -> list[int]:
    async with httpx.AsyncClient() as client:
        results = []
        for u in urls:
            results.append(await fetch(client, u))
        return results


async def main() -> None:
    t0 = time.perf_counter()
    codes = await fetch_all_concurrent(URLS)
    print(f"concurrent: {time.perf_counter() - t0:.2f}s, codes={codes}")

    t0 = time.perf_counter()
    codes = await fetch_all_serial(URLS)
    print(f"serial    : {time.perf_counter() - t0:.2f}s, codes={codes}")


if __name__ == "__main__":
    # Each /delay/1 takes ~1s server-side. Serial ~10s; concurrent ~1-2s.
    asyncio.run(main())
