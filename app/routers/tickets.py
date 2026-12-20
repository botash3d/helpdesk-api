from fastapi import APIRouter,HTTPException,Depends,status,Query,Request
from app.models.tickets import Ticket,Ticket_status
from app.models import User,Roles
from app.schemas.tickets import *
from app.database import get_db
from sqlalchemy.orm import Session
from typing import Optional
from app.auth.dependencies import get_current_user
from app.repositories.ticket_repo import get_tickets_for_user,get_ticket_for_user
from app.services.notifications import send_notification
from app.models import Job, JobStatus
from app.middleware.rate_limit import rate_limiter
import json

router = APIRouter(
    prefix="/tickets",
    tags=["tickets"],
    dependencies=[Depends(rate_limiter)]
)

@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket: TicketCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_ticket = Ticket(
        title=ticket.title,
        description=ticket.description,
        owner_id=current_user.id,
        status=Ticket_status.active
    )
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    job = Job(
        type="send_notification",
        payload=json.dumps({"ticket_id": new_ticket.id}),
        user_id=current_user.id,
        status=JobStatus.pending,
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    await request.app.state.redis.enqueue_job("send_notification", job.id, new_ticket.id)

    await request.app.state.redis.delete("stats:summary")
    return new_ticket

@router.get("/",response_model=TicketListResponse)
def get_all_tickets(ticket_status:Optional[Ticket_status]=Query(None,alias="status"),
                    current_user:User=Depends(get_current_user),
                    priority:Optional[Priorities]=None,
                    page:int=Query(1,ge=1),
                    page_size:int=Query(10,ge=5,le=100),
                    db:Session=Depends(get_db)):
    filters =[]
    if ticket_status is not None:
        filters.append(Ticket.status==ticket_status)
    if priority is not None:
        filters.append(Ticket.priority==priority)

    query = get_tickets_for_user(db,current_user,filters)
    total = query.count()
    tickets = (query.order_by(Ticket.id)
               .offset((page-1)*page_size)
               .limit(page_size)
               .all())
    return {"count":total,"tickets":tickets}

@router.get("/{id}",response_model=TicketResponse)
def ticket_with_id(id:int,current_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    ticket = get_ticket_for_user(db,current_user,id)
    if not ticket:
        raise HTTPException(status_code=404,detail="Ticket Not Found")
    return ticket

@router.put("/{id}",response_model=TicketResponse,status_code=status.HTTP_200_OK)
async def update_full_ticket(id:int , body:TicketUpdate ,
                    request: Request , 
                    current_user:User=Depends(get_current_user),
                    db:Session=Depends(get_db)):
    t = get_ticket_for_user(db,current_user,id)
    if not t:
        raise HTTPException(status_code=404,detail="Ticket Not Found")
    for k , v in body.model_dump().items():
        setattr(t,k,v)
    db.commit()
    db.refresh(t)

    await request.app.state.redis.delete("stats:summary")
    return t

@router.patch("/{id}",response_model=TicketResponse,status_code=status.HTTP_200_OK)
async def update_partial_content(id:int , body:TicketPartialUpdate , request:Request ,
                                 current_user:User=Depends(get_current_user) , 
                                 db:Session=Depends(get_db)):
    t = get_ticket_for_user(db,current_user,id)
    if not t:
        raise HTTPException(status_code=404,detail="Ticket Not Found")
    for k , v in body.model_dump(exclude_unset=True).items():
        setattr(t,k,v)

    db.commit()
    db.refresh(t)

    await request.app.state.redis.delete("stats:summary")
    return t

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(id: int, request: Request ,
                        current_user: User = Depends(get_current_user), 
                        db: Session = Depends(get_db)):
    ticket = get_ticket_for_user(db, current_user, id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket Not Found")
    db.delete(ticket)
    db.commit()

    await request.app.state.redis.delete("stats:summary")