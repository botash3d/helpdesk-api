from enum import Enum

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import relationship

from app.database import Base


class Order_status(str,Enum):
    delivered = 'delivered'
    shipped = 'shipped'




class Order(Base):
    __tablename__="orders"

    id = Column(Integer,primary_key=True,index=True)
    user_id = Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
    item = Column(String,nullable=False)
    amount = Column(Numeric(10,2),nullable=False)
    status = Column(ENUM(Order_status,name="order_status"),nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now(),nullable=False)

    owner = relationship("User",back_populates="orders")