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



class Order(BaseModel):
    __tablename__ = "orders"

    quantity = Column(Integer, nullable=True)

    # Foreign keys
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)

    # Relationships
    user = relationship("User", back_populates="orders")
    product = relationship("Product", back_populates="orders")











































class FirebaseToken(BaseModel):
    __tablename__ = "firebase_tokens"

    id = Column(Integer, primary_key=True)
    token = Column(String, nullable=False)
