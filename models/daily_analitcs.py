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



class AnalyticsDaily(BaseModel):
    __tablename__ = "analytics_daily"

    date = Column(Date, nullable=False)
    region = Column(String(100), nullable=False)
    category = Column(String(100), nullable=False)
    product_id = Column(String(50), nullable=False)
    payment_type = Column(String(50), nullable=False)

    total_revenue = Column(Float, default=0)
    total_profit = Column(Float, default=0)
    total_quantity = Column(Integer, default=0)

    __table_args__ = (
        Index("ix_analytics_date_category", "date", "category"),
        Index("ix_analytics_date_region", "date", "region"),
        Index("ix_analytics_date_product", "date", "product_id"),
    )
