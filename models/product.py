from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel

class Product(BaseModel):
    __tablename__ = "products"

    name = Column(String, nullable=True)
    price = Column(Float, nullable=True)

    orders = relationship("Order", back_populates="product")