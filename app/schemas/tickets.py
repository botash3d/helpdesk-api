from pydantic import BaseModel,Field , ConfigDict ,field_validator
from app.models.tickets import Ticket_status,Priorities
from datetime import datetime


class TicketCreate(BaseModel):
    title:str = Field(min_length=3,max_length=120)
    description:str | None = None
    priority:Priorities
    owner_id:int

class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int
    title:str
    description:str | None = None
    status:Ticket_status
    priority:Priorities
    owner_id:int
    created_at:datetime

class TicketListResponse(BaseModel):
    count: int
    tickets: list[TicketResponse]
class TicketUpdate(BaseModel):
    title: str =Field(min_length=3,max_length=120)
    description: str | None = None
    status: Ticket_status
    priority: Priorities

class TicketPartialUpdate(BaseModel):
    @field_validator("status","priority")
    @classmethod
    def not_null(cls,v):
        if v is None:
            raise ValueError("cannot be null")
        return v
    model_config = ConfigDict(extra="forbid")
    status: Ticket_status | None = None
    priority: Priorities | None = None