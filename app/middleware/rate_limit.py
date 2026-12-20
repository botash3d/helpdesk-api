import time

from fastapi import Depends, HTTPException, Request, status

from app.auth.dependencies import get_current_user
from app.models import User

RATE_LIMIT = 60       # requests
WINDOW_SECONDS = 60   # per this many seconds

async def rate_limiter(request: Request, current_user: User = Depends(get_current_user)):
    redis_client = request.app.state.redis
    key = f"ratelimit:{current_user.id}"
    now = time.time()

    try:
        await redis_client.zremrangebyscore(key, 0, now - WINDOW_SECONDS)
        count = await redis_client.zcard(key)

        if count >= RATE_LIMIT:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
                headers={"Retry-After": str(WINDOW_SECONDS)},
            )

        await redis_client.zadd(key, {str(now): now})
        await redis_client.expire(key, WINDOW_SECONDS)

    except HTTPException:
        # a real 429 from the logic above — not a Redis failure, let it propagate
        raise
    except Exception:
        print("REDIS UNAVAILABLE - rate limiting skipped, request allowed through")