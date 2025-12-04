"""Module contains additional method to work with loads"""

from sqlalchemy import update, func
from crud.base import CRUDBase
from models import Product
from schemas.product import ProductBase, ProductCreate, ProductRead,ProductUpdate 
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



    async def product_bulk_create(self, db: AsyncSession, objs_in: List[ProductCreate]) -> None:
        valid_objs = [obj for obj in objs_in if obj.price and obj.name]
        if not valid_objs:
            return

        stmt = insert(self.model).values([obj.dict() for obj in valid_objs])
        try:
            await db.execute(stmt)
            await db.commit()
        except IntegrityError as e:
            await db.rollback()
            raise
        except SQLAlchemyError as e:
            await db.rollback()
            raise
    
    async def get_products( 
        self,
        db: AsyncSession,
    ):
        """Return multiple objects with pagination and sorting"""
        query = select(self.model)
        return query


product_crud: CRUDProduct = CRUDProduct(Product)
