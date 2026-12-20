from enum import Enum

from sqlalchemy import Column, DateTime, Integer, String, func
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import relationship

from app.database import Base


class Roles(str,Enum):
    customer='customer'
    agent='agent'

class User(Base):
    __tablename__="users"

    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False)
    email = Column(String,unique=True,index=True,nullable=False)
    hashed_password = Column(String,nullable=False)
    role = Column(ENUM(Roles,name='user_role'),nullable=False,default=Roles.customer)
    created_at = Column(DateTime(timezone=True),server_default=func.now(),nullable=False)

    tickets = relationship("Ticket",back_populates="owner",cascade="all , delete-orphan", passive_deletes=True)

    orders = relationship("Order",back_populates="owner",cascade="all , delete-orphan", passive_deletes=True)
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")