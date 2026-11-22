from fastapi import APIRouter,HTTPException,Depends,status
from app.models import User
from app.schemas.users import *
from sqlalchemy.orm import Session
from app.database import get_db


router = APIRouter(
    prefix="/users",
    tags=["users"]
)


@router.post("/",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def create_user(user:UserCreate,db:Session=Depends(get_db)):
    db_user=db.query(User).filter(User.email==user.email).first()
    if db_user:
        raise HTTPException(status_code=400,detail="Email already exists")
    new_user=User(name=user.name,email=user.email,hashed_password=user.hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "id":new_user.id,
        "name":new_user.name,
        "email":new_user.email,
        "role":new_user.role
    }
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

