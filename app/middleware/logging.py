import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("request_logger")

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id=str(uuid.uuid4())
        start=time.perf_counter()

        response = await call_next(request)

        duration_ms = (time.perf_counter()-start)*1000
        response.headers["X-Request-ID"] = request_id
        logger.info(
            f"request_id={request_id} method={request.method} path={request.url.path}"
            f"status={response.status_code} duration_ms={duration_ms:.2f}"
        )
        return response