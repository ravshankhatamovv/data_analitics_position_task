"""Module contains additional method to work with loads"""

from sqlalchemy import update, func
from crud.base import CRUDBase
from models import Product
from schemas.product import ProductBase, ProductCreate, ProductResponse,ProductUpdate 
from typing import Optional, TypeVar, Literal
from fastapi import (
    HTTPException,
    status
)

from sqlalchemy import asc, desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import Base
from sqlalchemy.sql import and_, text
from sqlalchemy.orm import joinedload, selectinload 
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from typing import Optional, TypeVar, Literal, List
from sqlalchemy import insert

BASE_URL = "/api/"
ModelType = TypeVar("ModelType", bound=Base)


class CRUDProduct(CRUDBase[Product, ProductCreate, ProductUpdate]):



    async def product_bulk_create(self, db: AsyncSession, objs_in: list):

        valid_objs = []

        for obj in objs_in:
            if isinstance(obj, dict):
                data = obj
            else:
                data = obj.dict()

            if data.get("cost_price") and data.get("product_name"):
                valid_objs.append(data)

        if not valid_objs:
            return

        stmt = insert(self.model).values(valid_objs)

        try:
            await db.execute(stmt)
            await db.commit()

        except Exception:
            await db.rollback()
            raise
        
    async def get_products( 
        self,
        db: AsyncSession,
    ):
        """Return multiple objects with pagination and sorting"""
        query = select(self.model)
        return query

    async def get_all_id_cost_price(self, db: AsyncSession):

        result = await db.execute(
            select(
                self.model.product_id,
                self.model.cost_price
            )
        )

        return result.all()


product_crud: CRUDProduct = CRUDProduct(Product)
