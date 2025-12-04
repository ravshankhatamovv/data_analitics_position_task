import asyncio
from logging.config import fileConfig

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.engine import Connection
from alembic import context

from db.session import DB, HOSTNAME, PASSWORD, USERNAME
from models.base import Base  # ichida barcha modellaring import qilingan bo‘lsin

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

DB_URL = f"postgresql+asyncpg://{USERNAME}:{PASSWORD}@{HOSTNAME}:5432/{DB}"
config.set_main_option("sqlalchemy.url", DB_URL)

target_metadata = Base.metadata


def include_name(name, type_, parent_names):
    if type_ == "schema":
        return False
    return True


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_name=include_name,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    connectable = create_async_engine(DB_URL)

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
