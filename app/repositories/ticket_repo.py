from app.models import Ticket,Ticket_status,Roles,User
from sqlalchemy.orm import Session

def get_ticket_for_user(db:Session,current_user:User,ticket_id:int):
    ticket = db.get(Ticket,ticket_id)
    if not ticket:
        return None
    if current_user.role!=Roles.agent and ticket.owner_id != current_user.id:
        return None
    return ticket

def get_tickets_for_user(db:Session,current_user:User,filters:list):
    query=db.query(Ticket).filter(*filters)
    if current_user.role != Roles.agent:
        query = query.filter(current_user.id==Ticket.owner_id)
    return query

