import enum
from datetime import datetime,timezone
from sqlalchemy import Column,Integer,String,Text,DateTime,ForeignKey
from sqlalchemy.dialects.postgresql import ENUM
from app.database import Base

class JobStatus(str,enum.Enum):
    pending = "pending"
    done = "done"
    failed = "failed"

class Job(Base):
    __tablename__="jobs"

    id = Column(Integer,primary_key=True,index=True)
    type = Column(String,nullable=False)
    payload = Column(Text,nullable=False)
    status = Column(ENUM(JobStatus, name="job_status"), nullable=False, default=JobStatus.pending)
    attempts = Column(Integer,nullable=False,default=0)
    error = Column(Text,nullable=True)
    created_at = Column(DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)