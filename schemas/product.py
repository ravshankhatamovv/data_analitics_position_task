import code
from pydantic import BaseModel, EmailStr, condecimal, conint, Field
from datetime import datetime, date
from typing import Optional, List, Dict


class ProductBase(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0, description="Price must be greater than zero")

class ProductCreate(ProductBase):
    """
    Schema for creating a new User entry.
    """
    pass
class ProductUpdate(ProductBase):
    """"
    Schema for updating an existing User entry.
    """
    pass


class ProductRead(ProductBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProductDataUploading(BaseModel):
    message: str
    