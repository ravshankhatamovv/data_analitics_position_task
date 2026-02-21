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
    Index
)

from sqlalchemy.sql import func

"""
order_id,customer_id,product_id,category,price,quantity,order_date,region,payment_type
"""

class Sales(BaseModel):
    __tablename__ = "sales"

    # Business Data
    order_id = Column(Integer, index=True)
    customer_id = Column(Integer, index=True)
    product_id = Column(String(50), index=True)
    category = Column(String(100), index=True)
    price = Column(Float)
    quantity = Column(Integer)
    order_date = Column(Date, index=True) 
    region = Column(String(100), index=True)
    payment_type = Column(String(50))
    
    # Calculated data
    revenue = Column(Float)
    profit = Column(Float)

    # Complex index
    __table_args__ = (
            Index('ix_sales_date_region', 'order_date', 'region'),
        )
    def __repr__(self):
        return f"<Sales(order_id={self.order_id}, product={self.product_id}, price={self.price})>"























class FirebaseToken(BaseModel):
    __tablename__ = "firebase_tokens"

    id = Column(Integer, primary_key=True)
    token = Column(String, nullable=False)
