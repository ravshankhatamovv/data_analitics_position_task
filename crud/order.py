"""Module contains additional method to work with loads"""

from sqlalchemy import update, func
from crud.base import CRUDBase
from models import Order, User, Product
from schemas.order import OrderBase, OrderCreate, OrderRead,OrderUpdate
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
from sqlalchemy.orm import aliased



BASE_URL = "/api/"
ModelType = TypeVar("ModelType", bound=Base)


class CRUDOrder(CRUDBase[Order, OrderCreate, OrderUpdate]):

    async def order_bulk_create(self, db: AsyncSession, objs_in: List[OrderCreate], batch_size: int = 500):
        valid_objs = [obj for obj in objs_in if obj.quantity and obj.user_id and obj.product_id]

        for i in range(0, len(valid_objs), batch_size):
            batch = valid_objs[i:i+batch_size]
            stmt = insert(Order).values([obj.dict() for obj in batch])
            await db.execute(stmt)
            await db.commit()


    async def get_orders(self, db: AsyncSession):

        query = (
            select(
                Order.id,
                Order.created_at,
                User.name.label("user_name"),
                Product.name.label("product_name"),
                (Order.quantity * Product.price).label("total_price_per_order"),
                Order.quantity,
                Product.price,
                Order.user_id,
                Order.product_id,
                Order.is_active,
                Order.updated_at,
            )
            .join(User, Order.user_id == User.id)
            .join(Product, Order.product_id == Product.id)
        )

        return query 

order_crud: CRUDOrder = CRUDOrder(Order)
