from enum import Enum
from .base import BaseModel
from sqlalchemy.orm import relationship
from sqlalchemy import (
    Column, 
    String, 
    BigInteger, 
    Boolean, 
    DateTime, 
    Enum as SQLAEnum, 
    ForeignKey, 
    Table, 
    event, 
    select, 
    Date, 
    text,
    Integer,
    Float,
)

from sqlalchemy.sql import func



class User(BaseModel):
    """
    Docstring for User:
    Represents a user in the system.    
    """

    __tablename__ = "users"
    name = Column(String, nullable=True)
    email = Column(String, nullable=False)

    orders = relationship("Order", back_populates="user")
