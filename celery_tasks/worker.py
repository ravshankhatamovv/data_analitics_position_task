from celery import Celery
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.dialects.postgresql import insert
import asyncio
import os
from logs import callback_logger
import json
import re
from celery_tasks.utils import *
from db.session import get_or_create_engine,get_or_create_session, get_or_create_sync_engine, get_or_create_sync_session
from crud.daily_analitics import daily_analitics_crud
CELERY_BROKER_URL = "redis://redis-cache-task:6379/0"  # Use Redis as the broker
CELERY_RESULT_BACKEND = "redis://redis-cache-task:6379/1"  # Store results in Redis
LOAD_DATA_SENDER_EMAIL = os.getenv("LOAD_DATA_SENDER_EMAIL",)
from main import redis_client
app = Celery("tasks", broker=CELERY_BROKER_URL)
app.conf.broker_url = os.environ.get("CELERY_BROKER_URL", CELERY_BROKER_URL)
app.conf.result_backend = os.environ.get("CELERY_RESULT_BACKEND", CELERY_RESULT_BACKEND)
from datetime import date, timedelta

@app.task(bind=True, autoretry_for=(Exception,), retry_backoff=True)
def nightly_analytics_rebuild(self):

    from datetime import date, timedelta
    import asyncio

    target_date = date.today() - timedelta(days=1)

    async def run():
        async with get_or_create_session() as db:
            await daily_analitics_crud.rebuild_one_day(db, target_date)

        version = await redis_client.get("analytics:version")
        new_version = int(version or 0) + 1
        await redis_client.set("analytics:version", new_version)

    asyncio.run(run())
