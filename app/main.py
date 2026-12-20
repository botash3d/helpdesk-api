from arq import create_pool
from arq.connections import RedisSettings
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.database import get_db
from app.middleware.logging import RequestLoggingMiddleware
from app.routers import auth, demo, jobs, stats, tickets, users
from app.config import settings

app= FastAPI()

app.add_middleware(RequestLoggingMiddleware)

app.include_router(tickets.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(demo.router)
app.include_router(jobs.router)
app.include_router(stats.router)

@app.on_event("startup")
async def on_startup():
    app.state.redis = await create_pool(RedisSettings(host=settings.REDIS_HOST, port=settings.REDIS_PORT))


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "db": "up"}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "error", "db": "down"})

@app.exception_handler(StarletteHTTPException)
async def http_exc_handler(request:Request,exc:StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error":{"code":exc.status_code,"message":str(exc.detail)}}
    )

@app.exception_handler(RequestValidationError)
async def validation_exc_handler(request:Request,exc:RequestValidationError):
    first=exc.errors()[0]
    field='.'.join(str(p) for p in first["loc"] if p!= "body")
    return JSONResponse(
        status_code=422,
        content={"error":{"code":422,"message":f"{field}:{first['msg']}"}}
    )
@app.exception_handler(Exception)
async def unhandled_exc_handler(request:Request,exc:Exception):
    return JSONResponse(
        status_code=500,
        content={"error":{"code":500,"message":"Internal Server Error"}}
    )