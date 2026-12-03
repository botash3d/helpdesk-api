from fastapi import APIRouter,HTTPException,Depends,status
from app.models import User
from app.schemas.users import *
from sqlalchemy.orm import Session
from app.database import get_db


router = APIRouter(
    prefix="/users",
    tags=["users"]
)



@router.get("/",response_model=list[UserResponse])
def get_users(skip:int=0,limit:int=50,db:Session=Depends(get_db)):
    return db.query(User).offset(skip).limit(limit).all()
@router.delete("/{id}")
def delete_user(id:int,db:Session=Depends(get_db)):
    user=db.get(User,id)
    if not user:
        raise HTTPException(status_code=404 , detail="User not Found")
    db.delete(user)
    db.commit()

