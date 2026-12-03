from fastapi import APIRouter,HTTPException,Depends,status,Query
from app.models.tickets import Ticket,Ticket_status
from app.models import User
from app.schemas.tickets import *
from app.database import get_db
from sqlalchemy.orm import Session
from typing import Optional
from app.security import get_current_user

router = APIRouter(
    prefix="/tickets",
    tags=["tickets"]
)

@router.post("/",response_model=TicketResponse,status_code=status.HTTP_201_CREATED)
def create_ticket(ticket:TicketCreate,current_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    if not db.get(User,ticket.owner_id):
        raise HTTPException(status_code=404,detail="Owner Not Found")
    new_ticket = Ticket(**ticket.model_dump())
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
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

    query = db.query(Ticket).filter(*filters)
    total = query.count()
    tickets = query.order_by(Ticket.id).offset((page-1)*page_size).limit(page_size).all()
    return {"count":total,"tickets":tickets}

@router.get("/{id}",response_model=TicketResponse)
def ticket_with_id(id:int,current_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    ticket = db.get(Ticket,id)
    if not ticket:
        raise HTTPException(status_code=404,detail="Ticket Not Found")
    return ticket

@router.put("/{id}",response_model=TicketResponse,status_code=status.HTTP_200_OK)
def update_full_ticket(id:int  , body:TicketUpdate,current_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    t = db.get(Ticket,id)
    if not t:
        raise HTTPException(status_code=404,detail="Ticket Not Found")
    for k , v in body.model_dump().items():
        setattr(t,k,v)
    db.commit()
    db.refresh(t)

    return t
@router.patch("/{id}",response_model=TicketResponse,status_code=status.HTTP_200_OK)
def update_partial_content(id:int,body:TicketPartialUpdate,current_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    t = db.get(Ticket,id)
    if not t:
        raise HTTPException(status_code=404,detail="Ticket Not Found")
    for k , v in body.model_dump(exclude_unset=True).items():
        setattr(t,k,v)

    db.commit()
    db.refresh(t)

    return t

@router.delete("/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(id:int,current_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    ticket = db.get(Ticket,id)
    if not ticket:
        raise HTTPException(status_code=404,detail="Ticket Not Found")
    db.delete(ticket)
    db.commit()