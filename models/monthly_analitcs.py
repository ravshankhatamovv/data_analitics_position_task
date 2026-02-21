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



class AnalyticsMonthly(BaseModel):
    __tablename__ = "analytics_monthly"

    month = Column(Date, index=True)
    total_revenue = Column(Float)
    total_profit = Column(Float)