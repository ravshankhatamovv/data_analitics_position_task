"""Module contains base CRUD methods for any object"""


from typing import TypeVar, Generic, List, Optional, Dict, Any, Type

from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import asc, desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import insert

from db.session import Base
from models import FirebaseToken

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Class contains base CRUD methods for any object"""

    def __init__(self, model: Type[ModelType]):
        self.model = model

    async def get(self, db: AsyncSession, item_id: int):
        """Return the object by given id"""
        query = select(self.model).where(self.model.id == item_id)
        item = await db.execute(query)

        return item.scalars().one_or_none()

    async def get_by_field(
        self, 
        db: AsyncSession, 
        field_name: str, 
        field_value: Any
    ) -> Optional[ModelType]:
        """
        Return the first record matching a given field == field_value.
        Example usage: crud_obj.get_by_field(db, "documenso_document_id", 123)
        """
        # Build a SQLAlchemy select that compares a given column to the given value
        column_attr = getattr(self.model, field_name, None)
        if column_attr is None:
            raise ValueError(f"Field '{field_name}' not found on model '{self.model.__name__}'.")

        query = select(self.model).where(column_attr == field_value)
        result = await db.execute(query)
        return result.scalars().first()

    async def get_multi(
        self,
        db: AsyncSession,
        *,
        filter_name: str,
        filter_value: int,
        offset: int = 0,
        limit: int = 10,
        sort_by: str = None,
    ) -> list[ModelType]:
        """Returns a list of objects with possibility to create filter by 1 field and sort"""
        if not filter_name or not filter_value:
            query = select(self.model).offset(offset).limit(limit)
        else:
            column = getattr(self.model, filter_name)
            query = (
                select(self.model)
                .where(column.ilike(f"%{filter_value}%"))
                .offset(offset)
                .limit(limit)
            )

        if sort_by:
            if sort_by.startswith("-"):
                column = getattr(self.model, sort_by[1:])
                query = query.order_by(desc(column))
            else:
                column = getattr(self.model, sort_by)
                query = query.order_by(asc(column))

        items = await db.execute(query)

        return items.scalars().all()

    async def create(
        self, db: AsyncSession, *, new_data: CreateSchemaType
    ):
        """Creates and returns new object"""
        # obj_in_data = jsonable_encoder(new_data)

        new_item = self.model(**new_data)

        db.add(new_item)

        await db.commit()
        await db.refresh(new_item)

        return new_item

    async def bulk_create(self, db: AsyncSession, new_data_list: List[dict]) -> None:
        """Bulk creates new objects"""
        objs_in_data = [jsonable_encoder(data) for data in new_data_list]
        await db.execute(insert(self.model), objs_in_data)
        await db.commit()

    @staticmethod
    async def update(
        db: AsyncSession, *, item: ModelType, new_data: UpdateSchemaType
    ) -> ModelType:
        """Updates object with given data and returns it"""
        if isinstance(new_data, dict):
            update_data = new_data
        else:
            update_data = new_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(item, field, value)

        db.add(item)
        await db.commit()
        await db.refresh(item)

        return item

    @staticmethod
    async def remove(db: AsyncSession, *, object_to_delete: ModelType) -> ModelType:
        """Removes given object. Awaits the object to delete it"""
        await db.delete(object_to_delete)
        await db.commit()

        return object_to_delete


firebase_token_crud_base: CRUDBase = CRUDBase(FirebaseToken)
