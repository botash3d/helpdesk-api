import time
from collections import defaultdict

from fastapi import HTTPException, Request, status

MAX_ATTEMPTS=5
WINDOW_SECONDS=60

_attemps:dict[str,list[float]]=defaultdict(list)

def check_login_rate_limit(request:Request):
    ip=request.client.host
    now=time.time()

    _attemps[ip]=[t for t in _attemps[ip] if now-t<WINDOW_SECONDS]

    if len(_attemps[id])>=MAX_ATTEMPTS:
        oldest=_attemps[ip][0]
        retry_after=int(WINDOW_SECONDS-(now-oldest))+1
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please try again later.",
            headers={"Retry-After":str(retry_after)},
        )
    _attemps[ip].append(now)