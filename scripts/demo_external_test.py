import asyncio
import time

import httpx


async def hit_once_async(client, i):
    start = time.perf_counter()
    resp = await client.get("http://localhost:8000/demo/external")
    print(f"Request {i}: {resp.status_code} in {time.perf_counter() - start:.2f}s")


async def main_concurrent():
    timeout = httpx.Timeout(30.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        start = time.perf_counter()
        await asyncio.gather(*[hit_once_async(client, i) for i in range(10)])
        print(f"\nTotal wall time for 10 concurrent: {time.perf_counter() - start:.2f}s")


def main_sequential():
    with httpx.Client(timeout=30.0) as client:
        start = time.perf_counter()
        for i in range(10):
            req_start = time.perf_counter()
            resp = client.get("http://localhost:8000/demo/external")
            print(f"Request {i}: {resp.status_code} in {time.perf_counter() - req_start:.2f}s")
        print(f"\nTotal wall time for 10 sequential: {time.perf_counter() - start:.2f}s")


if __name__ == "__main__":
    print("--- Concurrent ---")
    asyncio.run(main_concurrent())
    print("\n--- Sequential ---")
    main_sequential()