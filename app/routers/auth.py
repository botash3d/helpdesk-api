from app.config import settings
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter,Depends,HTTPException,status
from app.models import User
from app.schemas.users import UserCreate,UserResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.security import hash_password,verify_password,create_access_token,decode_access_token
from sqlalchemy.exc import IntegrityError



router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

@router.post("/register",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def create_user(user:UserCreate,db:Session=Depends(get_db)):
    db_user=db.query(User).filter(User.email==user.email).first()
    if db_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="Email already exists")
    passwd_hash = hash_password(user.password)
    new_user=User(name=user.name,email=user.email,hashed_password=passwd_hash,role=user.role)
    db.add(new_user)
    try:
        db.flush()
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="Email already exists")
    db.refresh(new_user)
    return new_user

@router.post("/login")
def login_user(form_data:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)):
    user = db.query(User).filter(User.email==form_data.username).first()
    if not user or not verify_password(user.hashed_password,form_data.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Incorrect Mail Or Password")
    access_token=create_access_token({"sub":user.email})
    return {"access_token":access_token,"token_type":"bearer"}