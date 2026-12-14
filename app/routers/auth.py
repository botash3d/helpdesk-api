from app.config import settings
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter,Depends,HTTPException,status
from app.models import User,RefreshToken
from app.schemas.users import UserCreate,UserResponse
from app.schemas.auth import RefreshTokenRequest,LogoutRequest,TokenPairResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.security import hash_password,verify_password,hash_token,generate_raw_token
from app.auth.jwt import create_access_token,decode_access_token
from sqlalchemy.exc import IntegrityError
from app.repositories.refresh_token_repo import get_by_hash,revoke_all_for_user,rotate,revoke_one
from app.repositories.user_repo import get_by_email
from datetime import datetime,timezone,timedelta
from app.auth.rate_limit import check_login_rate_limit


router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

@router.post("/register",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def create_user(user:UserCreate,db:Session=Depends(get_db)):
    db_user=get_by_email(db,user.email)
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

@router.post("/login", response_model=TokenPairResponse, dependencies=[Depends(check_login_rate_limit)])
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = get_by_email(db, form_data.username)
    if not user or not verify_password(user.hashed_password, form_data.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect Mail Or Password")

    access_token = create_access_token({"sub": user.email})

    raw_refresh_token = generate_raw_token()
    refresh_row = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(raw_refresh_token),
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_TTL_DAYS),
    )
    db.add(refresh_row)
    db.commit()

    return {"access_token": access_token, "refresh_token": raw_refresh_token}

@router.post("/refresh",response_model=TokenPairResponse)
def refresh_token_endpoint(body:RefreshTokenRequest,db:Session=Depends(get_db)):
    raw_token=body.refresh_token
    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Refresh token required")

    row = get_by_hash(db,hash_token(raw_token))
    if row is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid refresh token")

    if row.revoked:
        revoke_all_for_user(db,row.user_id)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Refresh token reuse detected; all sessions revoked")

    if row.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Refresh token expired")

    new_raw_token = generate_raw_token()
    new_row = RefreshToken(
        user_id=row.user_id,
        token_hash=hash_token(new_raw_token),
        expires_at=datetime.now(timezone.utc)+timedelta(days=settings.REFRESH_TOKEN_TTL_DAYS)
    )
    rotate(db=db,old_row=row,new_row=new_row)

    return {
        "access_token":create_access_token({"sub":row.user.email}),
        "refresh_token":new_raw_token
    }

@router.post("/logout",status_code=status.HTTP_204_NO_CONTENT)
def logout(body:LogoutRequest,db:Session=Depends(get_db)):
    raw_token=body.refresh_token
    if not raw_token:
        return

    row = get_by_hash(db,hash_token(raw_token))
    if row is not None and not row.revoked:
        revoke_one(db,row)

    return