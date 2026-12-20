from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models import JobStatus


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    type: str
    status: JobStatus
    attempts: int
    error: str | None
    created_at: datetime
    updated_at: datetime