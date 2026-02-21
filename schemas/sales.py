from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import date, datetime


class SalesBase(BaseModel):
    order_id: int = Field(..., description="Buyurtma raqami")
    customer_id: int = Field(..., description="Mijoz raqami")
    product_id: str = Field(..., max_length=50)
    category: Optional[str] = Field(None, max_length=100)
    price: float = Field(..., gt=0, description="Sotilish narxi")
    quantity: int = Field(..., gt=0, description="Sotilgan miqdor")
    order_date: date = Field(..., description="Buyurtma sanasi (YYYY-MM-DD)")
    region: Optional[str] = Field(None, max_length=100)
    payment_type: Optional[str] = Field(None, max_length=50)


class SalesCreate(SalesBase):
    revenue: Optional[float] = None
    profit: Optional[float] = None


class SalesUpdate(BaseModel):
    price: Optional[float] = Field(None, gt=0)
    quantity: Optional[int] = Field(None, gt=0)
    region: Optional[str] = None
    payment_type: Optional[str] = None
    is_active: Optional[bool] = None

class SalesResponse(SalesBase):
    id: int
    revenue: float
    profit: float
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class SalesAnalytics(BaseModel):
    total_revenue: float
    total_profit: float
    average_margin: float
    total_orders: int


class SalesDataUploading(BaseModel):
    message: str
    