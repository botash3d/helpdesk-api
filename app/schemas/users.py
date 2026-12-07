from pydantic import BaseModel,EmailStr,Field , ConfigDict ,field_validator
from app.models.user import Roles

class UserCreate(BaseModel):
    name:str
    email:EmailStr
    password:str = Field(min_length=8)
    role:Roles

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int
    name:str
    email:EmailStr
    role:Roles
