"""Bounded, read-only load probe for a local Burnt Kingdoms development server.

This tool deliberately refuses remote hosts. It sends GET requests only to
/health and /api/catalog and is not intended for production load testing.
"""
from __future__ import annotations

import argparse
import asyncio
import math
import statistics
import time
from urllib.parse import urlsplit

import aiohttp


def validate_target(base_url: str, concurrency: int, duration: int) -> str:
    parsed = urlsplit(str(base_url or "").strip().rstrip("/"))
    if parsed.scheme != "http" or parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("Load testing is restricted to a local HTTP server.")
    if parsed.username or parsed.password:
        raise ValueError("Credentials are not allowed in the target URL.")
    if not 1 <= concurrency <= 20:
        raise ValueError("Concurrency must be between 1 and 20.")
    if not 1 <= duration <= 30:
        raise ValueError("Duration must be between 1 and 30 seconds.")
    return f"{parsed.scheme}://{parsed.netloc}"


async def run_probe(base_url: str, concurrency: int, duration: int) -> dict:
    base_url = validate_target(base_url, concurrency, duration)
    latencies: list[float] = []
    failures = 0
    deadline = time.monotonic() + duration
    timeout = aiohttp.ClientTimeout(total=5)
    connector = aiohttp.TCPConnector(limit=concurrency)

    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        async def worker():
            nonlocal failures
            while time.monotonic() < deadline:
                for path in ("/health", "/api/catalog"):
                    if time.monotonic() >= deadline:
                        break
                    started = time.monotonic()
                    try:
                        async with session.get(base_url + path) as response:
                            body = await response.read()
                            if response.status != 200 or not body:
                                failures += 1
                            else:
                                latencies.append((time.monotonic() - started) * 1000)
                    except (aiohttp.ClientError, asyncio.TimeoutError):
                        failures += 1

        await asyncio.gather(*(worker() for _ in range(concurrency)))

    ordered = sorted(latencies)
    p95_index = max(0, math.ceil(len(ordered) * 0.95) - 1)
    return {
        "requests_ok": len(latencies),
        "requests_failed": failures,
        "average_ms": round(statistics.fmean(latencies), 2) if latencies else None,
        "p95_ms": round(ordered[p95_index], 2) if ordered else None,
    }


async def main_async() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8080")
    parser.add_argument("--concurrency", type=int, default=5)
    parser.add_argument("--duration", type=int, default=10)
    args = parser.parse_args()
    try:
        result = await run_probe(args.base_url, args.concurrency, args.duration)
    except ValueError as exc:
        parser.error(str(exc))
    print(result)
    return 0 if result["requests_ok"] and not result["requests_failed"] else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main_async()))
