import argon2 
from argon2.exceptions import VerifyMismatchError,VerificationError
from fastapi import Depends,HTTPException,status
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError,jwt
from app.database import get_db,SessionLocal
from datetime import datetime,timezone,timedelta
from jose import jwt,JWTError
from app.config import settings
from app.models import User

pwd_hasher = argon2.PasswordHasher()

def hash_password(password:str)->str:
    hashed_password=pwd_hasher.hash(password)
    return hashed_password

def verify_password(hashed_pass:str,password:str)->bool:
    try:    
        pwd_hasher.verify(hashed_pass,password)
        return True
    except(VerificationError,VerifyMismatchError):
        return False

def create_access_token(data:dict)->str:
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,settings.SECRET_KEY,algorithm=settings.ALGORITHM)

def decode_access_token(token:str) -> dict | None:
    try:
        return jwt.decode(token,settings.SECRET_KEY,algorithms=[settings.ALGORITHM])
    except JWTError:
        return None

oauth_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(token:str =Depends(oauth_scheme),db:Session=Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could Not Validate Credentials",
        headers={"WWW-Authenticate":"Bearer"}
    )

    try:
        payload = jwt.decode(token,settings.SECRET_KEY,algorithms=[settings.ALGORITHM])
        print("PAYLOAD:", payload)
        user_email:str=payload.get("sub")
        print("USER_ID FROM TOKEN:", user_email, type(user_email))
        if user_email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.scalar(select(User).where(User.email==user_email))
    if user is None:
        raise credentials_exception
    return user
