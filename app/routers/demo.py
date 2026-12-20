import asyncio
import time

import httpx
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/demo", tags=["demo"])


@router.get("/blocking")
async def blocking_demo():
    """
    BAD: time.sleep() inside an async route blocks the entire event loop.
    Every other request — even unrelated ones — waits behind this one.
    """
    time.sleep(2)
    return {"status": "done"}


@router.get("/non_blocking")
async def non_blocking_demo():
    """
    GOOD: asyncio.sleep() yields control back to the event loop during
    the wait, so other requests can run concurrently.
    """
    await asyncio.sleep(2)
    return {"status": "done"}


@router.get("/blocking_sync")
def blocking_sync_demo():
    """
    ALSO GOOD (different mechanism): a plain `def` route runs in
    FastAPI's thread pool, not on the event loop. time.sleep() here
    only blocks its own thread, not the main loop — so concurrent
    requests still overlap, up to the thread pool size.
    """
    time.sleep(2)
    return {"status": "done"}


@router.get("/external")
async def external_demo():
    """
    Makes a real async HTTP call to a public API, with a 3-second
    timeout. If the external service doesn't respond in time, this
    route returns 504 instead of hanging indefinitely.
    """
    timeout = httpx.Timeout(3.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            resp = await client.get("https://httpbin.org/delay/1")
            resp.raise_for_status()
            return resp.json()
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail="Upstream service timed out")
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=502, detail=f"Upstream error: {e.response.status_code}")