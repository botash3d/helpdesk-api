from typing import ClassVar

from arq.connections import RedisSettings

from app.services.notifications import send_notification


async def startup(ctx):
    pass

async def shutdown(ctx):
    pass

class WorkerSettings:
    functions:ClassVar = [send_notification]
    on_startup = startup
    on_shutdown = shutdown
    redis_settings = RedisSettings(host="redis",port=6379)
    job_timeout = 60