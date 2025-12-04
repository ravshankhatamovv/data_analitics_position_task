"""Module contains function to create and return async session"""

from typing import AsyncGenerator, Generator

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session


from db.session import get_or_create_session

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with get_or_create_session() as session:
        try:
            yield session
        finally:
            await session.close()

# async def get_db() -> AsyncGenerator[AsyncSession, None]:
#     """Creates generator and returns async session"""
#     try:
#         db = get_or_create_session()
#         yield db
#     finally:
#         await db.close()


# Sync session uchun
# def get_sync_db() -> Generator[Session, None, None]:
#     try:
#         db = get_or_create_sync_session()
#         yield db
#     finally:
#         db.close()