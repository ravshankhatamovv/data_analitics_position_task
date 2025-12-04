import code
from pydantic import BaseModel, EmailStr, condecimal, conint
from datetime import datetime, date
from typing import Optional, List, Dict

class UserBase(BaseModel):
    email: Optional[EmailStr]
    name: Optional[str]


class UserCreate(UserBase):
    """
    Schema for creating a new User entry.
    """
    pass

class UserUpdate(UserBase):
    """"
    Schema for updating an existing User entry.
    """
    pass


class UserRead(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserDataUploading(BaseModel):
    message: str
