from enum import Enum

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import relationship

from app.database import Base


class Ticket_status(str,Enum):
    active='active'
    inactive='inactive'

class Priorities(str,Enum):
    high='high'
    medium='medium'
    low='low'

class Ticket(Base):
    __tablename__="tickets"

    id = Column(Integer,primary_key=True,index=True)
    title = Column(String(120),nullable=False)
    description = Column(String,nullable=True)
    status = Column(ENUM(Ticket_status,name="ticket_status"),default=Ticket_status.active,nullable=False)
    priority = Column(ENUM(Priorities,name="ticket_priority"),default=Priorities.medium,nullable=False)
    owner_id = Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    updated_at = Column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now(),nullable=False)
    
    owner = relationship("User",back_populates="tickets")

    __table_args__=(CheckConstraint(
        "length(title)>=3",
        name="check_title_min_length"
    ),)
