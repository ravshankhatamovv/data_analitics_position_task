import code
from pydantic import BaseModel, EmailStr, condecimal, conint, Field
from datetime import datetime, date
from typing import Optional, List, Dict

class OrderBase(BaseModel):
    quantity: Optional[float] = Field(default=None, gte=1, description="Quantity must be greater than one")
    user_id: Optional[int] = None
    product_id: Optional[int] = None

class OrderCreate(OrderBase):
    """
    Schema for creating a new User entry.
    """
    pass


class OrderUpdate(OrderBase):
    """"
    Schema for updating an existing User entry.
    """
    pass



class OrderRead(OrderBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    user_name: Optional[str]
    product_name: Optional[str]
    total_price_per_order: Optional[float]

    class Config:
        from_attributes = True


class OrderDataUploading(BaseModel):
    message: str
    