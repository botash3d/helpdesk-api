import asyncio
import time

import httpx


async def hit_once(client, i, url):
    start = time.perf_counter()
    try:
        resp = await client.get(url)
        elapsed = time.perf_counter() - start
        print(f"Request {i}: {resp.status_code} in {elapsed:.2f}s")
    except httpx.ReadTimeout:
        elapsed = time.perf_counter() - start
        print(f"Request {i}: TIMED OUT after {elapsed:.2f}s")

async def main():
    url = "http://localhost:8000/demo/blocking"  # change per test
    timeout = httpx.Timeout(30.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        start = time.perf_counter()
        await asyncio.gather(*[hit_once(client, i, url) for i in range(5)])
        total = time.perf_counter() - start
        print(f"\nTotal wall time for all 5: {total:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())