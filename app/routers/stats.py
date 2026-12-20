import json

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Ticket

router = APIRouter(
    prefix="/stats",
    tags=["stats"]
)


@router.get("/")
async def get_stats(request: Request, db: Session = Depends(get_db)):
    redis_client = request.app.state.redis
    cache_key = "stats:summary"

    try:
        cached = await redis_client.get(cache_key)
        if cached is not None:
            print("CACHE HIT")
            return json.loads(cached)
    except Exception:
        print("REDIS UNAVAILABLE - falling back to DB")
        cached = None

    print("CACHE MISS - querying DB")
    status_counts = db.execute(
        select(Ticket.status, func.count()).group_by(Ticket.status)
    ).all()
    priority_counts = db.execute(
        select(Ticket.priority, func.count()).group_by(Ticket.priority)
    ).all()

    result = {
        "by_status": dict(status_counts),
        "by_priority": dict(priority_counts)
    }

    try:
        await redis_client.set(cache_key, json.dumps(result), ex=60)
    except Exception:
        print("REDIS UNAVAILABLE - skipping cache write")
        
    return result