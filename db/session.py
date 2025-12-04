"""Module contains functions to handle db connection"""

import os

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine

USERNAME = os.getenv("RDS_USERNAME")
PASSWORD = os.getenv("RDS_PASSWORD")
DB = os.getenv("RDS_DB_NAME")
HOSTNAME = os.getenv("RDS_HOSTNAME")

SQLALCHEMY_DATABASE_URL = (
    f"postgresql+asyncpg://{USERNAME}:{PASSWORD}@{HOSTNAME}:5432/{DB}"
)
# SQLALCHEMY_DATABASE_URL = f"postgresql+asyncpg://{USERNAME}:{PASSWORD}@{HOSTNAME}/{DB}"
# Sync connection string
SYNC_DATABASE_URL = f"postgresql+psycopg2://{USERNAME}:{PASSWORD}@{HOSTNAME}:5432/{DB}"


Base = declarative_base()

__engine = None

__async_session = None


def get_or_create_engine() -> AsyncEngine:
    global __engine
    if not __engine:
        __engine = create_async_engine(
            SQLALCHEMY_DATABASE_URL, pool_size=25, max_overflow=35, future=True
        )
    return __engine

def get_or_create_session() -> AsyncSession:
    global __async_session
    if not __async_session:
        engine = get_or_create_engine()
        __async_session = sessionmaker(
            engine, expire_on_commit=False, class_=AsyncSession
        )
    return __async_session()


# def get_or_create_session() -> AsyncSession:
#     """Returns session"""
#     global __async_session
#     if not __async_session:
#         __async_session = sessionmaker(
#             __engine, expire_on_commit=False, class_=AsyncSession
#         )
#     return __async_session()


async def dispose_engine():
    """Closes db connection"""
    global __engine
    if __engine:
        await __engine.dispose()
    __engine = None




# --------------------
# SYNC ENGINE
# --------------------
__sync_engine = None
__sync_session_factory = None

def get_or_create_sync_engine():
    global __sync_engine
    if not __sync_engine:
        __sync_engine = create_engine(
            SYNC_DATABASE_URL, pool_size=15, max_overflow=30, future=True
        )
    return __sync_engine

def get_or_create_sync_session():
    """Returns sync session"""
    global __sync_session_factory
    if not __sync_session_factory:
        engine = get_or_create_sync_engine()
        __sync_session_factory = sessionmaker(
            bind=engine, autocommit=False, autoflush=False
        )
    return __sync_session_factory()

def dispose_sync_engine():
    """Closes sync db connection"""
    global __sync_engine
    if __sync_engine:
        __sync_engine.dispose()
    __sync_engine = None
