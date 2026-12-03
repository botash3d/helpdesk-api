import argon2 
from argon2.exceptions import VerifyMismatchError,VerificationError

from datetime import datetime,timezone,timedelta
from jose import jwt,JWTError
from app.config import settings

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