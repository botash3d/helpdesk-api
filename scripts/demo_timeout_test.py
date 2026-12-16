import httpx
import time

start = time.perf_counter()
resp = httpx.get("http://localhost:8000/demo/external", timeout=10)
print(f"{resp.status_code} in {time.perf_counter() - start:.2f}s")
print(resp.json())