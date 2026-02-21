"""Module contains additional method to work with loads"""

from sqlalchemy import update, func
from crud.base import CRUDBase
from models import User, Order, Product
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from schemas.user import UserBase, UserCreate, UserRead,UserUpdate
from typing import Optional, TypeVar, Literal, List
from fastapi import (
    HTTPException,
    status
)

from sqlalchemy import asc, desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import Base
from sqlalchemy.sql import and_, text
from sqlalchemy.orm import joinedload, selectinload 



BASE_URL = "/api/"
ModelType = TypeVar("ModelType", bound=Base)


class CRUDUser(CRUDBase[User, UserCreate, UserRead]):
    """Module contains additional method to work with rooms"""

    async def user_bulk_create(self, db: AsyncSession, objs_in: List[UserCreate]) -> None:
        # Faqat valid email-lar bilan ishlash
        valid_objs = [obj for obj in objs_in if obj.email]
        db.add_all([self.model(**obj.dict()) for obj in valid_objs])
        try:
            await db.commit()
        except IntegrityError as e:
            await db.rollback()
            raise
        except SQLAlchemyError as e:
            await db.rollback()
            raise

    async def get_users(
        self,
        db: AsyncSession,
    ):
        """Return multiple objects with pagination and sorting"""
        query = select(self.model)
        return query



    async def get_totals(self, db: AsyncSession, user_id: int):
        """
        Return total_spent, order_count, and avg_spent for a given user
        using users, orders, and products tables
        """
        query = (
            select(
                func.coalesce(func.sum(Order.quantity * Product.price), 0.0).label("total_spent"),
                func.count(Order.id).label("order_count"),
                func.coalesce(
                    func.sum(Order.quantity * Product.price) / func.nullif(func.count(Order.id), 0),
                    0.0
                ).label("avg_spent")
            )
            .select_from(Order) 
            .join(Product, Product.id == Order.product_id)
            .where(Order.user_id == user_id)
        )

        result = await db.execute(query)
        row = result.first()
        
        if row is None:
            return {
                "total_spent": 0.0,
                "order_count": 0,
                "avg_spent": 0.0
            }

        total_spent, order_count, avg_spent = row
        return {
            "total_spent": total_spent,
            "order_count": order_count,
            "avg_spent": avg_spent
        }

user_crud: CRUDUser = CRUDUser(User)
