from pydantic import BaseModel
from app.models.orders import Order_status
from datetime import datetime



class OrderCreate(BaseModel):
    user_id:int
    item:str
    amount:float
    status:Order_status

class OrderResponse(BaseModel):
    id:int
    user_id:int
    item:str
    amount:float
    status:Order_status
    created_at:datetime