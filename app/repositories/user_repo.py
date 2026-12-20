from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security import hash_password


def get_by_email(db:Session,email:str) -> User | None:
    return db.scalar(select(User).where(User.email==email))

def create(db:Session,email:str,password:str)->User:
    user=User(email=email,hashed_password=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user