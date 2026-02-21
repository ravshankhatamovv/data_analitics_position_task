"""Module contains additional method to work with loads"""
from collections import defaultdict
from crud.base import CRUDBase
from models import Sales, Product, AnalyticsDaily
from schemas.sales import (
    SalesBase, 
    SalesCreate, 
    SalesResponse,
    SalesUpdate, 
    SalesAnalytics
)

from schemas.daily_analitics import  BusinessMetricsResponse

from sqlalchemy import asc, desc, select, insert, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import Base
from sqlalchemy import insert

from typing import TypeVar, List
from datetime import date


BASE_URL = "/api/"
ModelType = TypeVar("ModelType", bound=Base)

class CRUDSales(CRUDBase[Sales, SalesCreate, SalesUpdate]):

    async def sales_bulk_create(self, db: AsyncSession, data_list: List[dict], batch_size: int = 1000):

        for i in range(0, len(data_list), batch_size):
            batch = data_list[i : i + batch_size]

            await db.execute(insert(Sales), batch)
        
        await db.commit()

    async def get_orders(self, db: AsyncSession):

        query = (
            select(
                self.model
            )
        )

        return query 

  
sales_crud: CRUDSales = CRUDSales(Sales)
