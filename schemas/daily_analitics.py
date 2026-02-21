from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field
from datetime import date
from typing import List, Optional

class AnalyticsBase(BaseModel):
    date: date
    region: str = Field(..., max_length=100)
    category: str = Field(..., max_length=100)
    product_id: str = Field(..., max_length=50)
    payment_type: str = Field(..., max_length=50)
    total_revenue: float = Field(default=0, ge=0)
    total_profit: float = Field(default=0)
    total_quantity: int = Field(default=0, ge=0)

class AnalyticsCreate(AnalyticsBase):

    pass
class AnalyticsUpdate(AnalyticsBase):

    pass

class AnalyticsRead(AnalyticsBase):

    id: int
    model_config = ConfigDict(from_attributes=True)



class BusinessMetricsResponse(BaseModel):

    total_revenue: float
    total_profit: float
    profit_margin: float  
    total_quantity: int

class TopProductPerformance(BaseModel):
 
    product_id: str
    total_revenue: float
    total_quantity: int

class RegionalPerformance(BaseModel):

    region: str
    total_revenue: float
    total_profit: float
    sold_products_number: int

class CategoryPerformance(BaseModel):

    category: str
    total_profit: float
    revenue_share: float 


class MonthlyTrendItem(BaseModel):
    month: str 
    revenue: float

class PaymentTypeDistribution(BaseModel):
    payment_type: str
    count: int
    revenue: float

class DayTypeComparison(BaseModel):
    day_type: str
    total_revenue: float

    