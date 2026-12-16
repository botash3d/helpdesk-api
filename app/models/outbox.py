from datetime import datetime , timezone
from sqlalchemy import Column,Integer,String,Text,DateTime,ForeignKey
from app.database import Base

class Outbox(Base):
    __tablename__="outbox"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False)    
    recipient = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    sent_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))