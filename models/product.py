from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel

"""
product_id,product_name,category,cost_price
"""
class Product(BaseModel):
    __tablename__ = "products"

    # Business Data
    product_id = Column(String(50), unique=True, index=True, nullable=False) 
    product_name = Column(String(255), nullable=True)
    category = Column(String(100), index=True, nullable=True)
    cost_price = Column(Float, nullable=True)

    def __repr__(self):
            return f"<Product(product_id={self.product_id}, name={self.product_name}, cost={self.cost_price})>"
    