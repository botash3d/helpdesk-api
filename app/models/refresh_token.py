from datetime import datetime
from sqlalchemy import Column,String,Integer,Boolean,ForeignKey,DateTime,Index,func
from sqlalchemy.orm import relationship
from app.models import User
from app.database import Base

class RefreshToken(Base):
    __tablename__="refresh_tokens"

    id = Column(Integer,primary_key=True,autoincrement=True)
    user_id=Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False,index=True)
    token_hash=Column(String(64),nullable=False,unique=True)

    issued_at=Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    expires_at=Column(DateTime(timezone=True),nullable=False)
    revoked=Column(Boolean,default=False,nullable=False)

    replaced_by_id=Column(Integer,ForeignKey("refresh_tokens.id"),nullable=True)

    user=relationship("User",back_populates="refresh_tokens")

Index(
    "ix_refresh_tokens_user_active",
    RefreshToken.user_id,
    RefreshToken.revoked,
    RefreshToken.expires_at
)