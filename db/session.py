import os
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine

USERNAME = os.getenv("RDS_USERNAME")
PASSWORD = os.getenv("RDS_PASSWORD")
DB = os.getenv("RDS_DB_NAME")
HOSTNAME = os.getenv("RDS_HOSTNAME")
DB_PORT = os.getenv("RDS_PORT", 5432)

SQLALCHEMY_DATABASE_URL = (
    f"postgresql+asyncpg://{USERNAME}:{PASSWORD}@{HOSTNAME}:{DB_PORT}/{DB}"
)

SYNC_DATABASE_URL = (
    f"postgresql+psycopg2://{USERNAME}:{PASSWORD}@{HOSTNAME}:{DB_PORT}/{DB}"
)

Base = declarative_base()

# ======================
# ASYNC
# ======================
__engine: AsyncEngine | None = None
__async_session_factory = None


def get_or_create_engine() -> AsyncEngine:
    global __engine
    if __engine is None:
        __engine = create_async_engine(
            SQLALCHEMY_DATABASE_URL,
            pool_size=25,
            max_overflow=35,
            future=True,
        )
    return __engine


@asynccontextmanager
async def get_or_create_session() -> AsyncSession:
    """
    SAFE async session
    """
    global __async_session_factory

    if __engine is None:
        get_or_create_engine()

    if __async_session_factory is None:
        __async_session_factory = sessionmaker(
            bind=__engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async with __async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def dispose_engine():
    global __engine
    if __engine:
        await __engine.dispose()
    __engine = None


# ======================
# SYNC
# ======================
__sync_engine = None
__sync_session_factory = None


def get_or_create_sync_engine():
    global __sync_engine
    if __sync_engine is None:
        __sync_engine = create_engine(
            SYNC_DATABASE_URL,
            pool_size=15,
            max_overflow=30,
            future=True,
        )
    return __sync_engine


def get_or_create_sync_session():
    """
    SAFE sync session
    """
    global __sync_session_factory

    if __sync_engine is None:
        get_or_create_sync_engine()

    if __sync_session_factory is None:
        __sync_session_factory = sessionmaker(
            bind=__sync_engine,
            autocommit=False,
            autoflush=False,
        )

    db = __sync_session_factory()
    try:
        return db
    except Exception:
        db.close()
        raise


def dispose_sync_engine():
    global __sync_engine
    if __sync_engine:
        __sync_engine.dispose()
    __sync_engine = None
