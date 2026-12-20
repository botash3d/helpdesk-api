from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.users import *

router = APIRouter(
    prefix="/users",
    tags=["users"]
)



@router.get("/",response_model=list[UserResponse])
def get_users(skip:int=0,limit:int=50,db:Session=Depends(get_db)):
    return db.query(User).offset(skip).limit(limit).all()
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.id != id and current_user.role != Roles.agent:
        raise HTTPException(status_code=403, detail="Not authorized to delete this user")

    user = db.get(User, id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

@router.get("/me")
async def read_current_user(current_user:User=Depends(get_current_user)):
    return current_user