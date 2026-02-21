from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi_pagination import Page
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi_pagination.ext.sqlalchemy import paginate 
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from models import Product
from api.dependencies import get_db
from crud.product import product_crud
from crud.daily_analitics import daily_analitics_crud
from crud.sales import sales_crud
from cache.analytics_cache import AnalyticsCache
from pydantic import ValidationError
import pandas as pd
import os
from fastapi_pagination import Page, Params
from fastapi_pagination.ext.sqlalchemy import paginate as sqlalchemy_paginate
from main import redis_client
import json
from typing import Any, Optional
from datetime import date
from .limiter import limiter
import asyncio

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

async def get_redis():
    return await redis_client.connect()

router = APIRouter(prefix="/analitcs", tags=["Analitics"])


@router.get("/metrics")
async def read_metrics(
    from_date: date,
    to_date: date,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis)
):

    cache = AnalyticsCache(redis)

    async def fetch():
        return await daily_analitics_crud.get_metrics(
            db=db,
            from_date=from_date,
            to_date=to_date
        )

    return await cache.get_or_set(
        metric="metrics",
        from_date=from_date,
        to_date=to_date,
        ttl=600,
        fetch_func=fetch
    )


@router.get("/performance")
async def performance(
    from_date: date,
    to_date: date,
    db: AsyncSession = Depends(get_db),
    redis = Depends(get_redis)
):

    cache = AnalyticsCache(redis)

    async def fetch():

        top_products = await daily_analitics_crud.top_10_products(db=db,from_date=from_date,to_date=to_date)
        worst_region = await daily_analitics_crud.worst_region(db=db,from_date=from_date,to_date=to_date)
        best_category= await daily_analitics_crud.most_profitable_category(db=db,from_date=from_date,to_date=to_date)
        
        return {
            "top_products": top_products,
            "worst_region": worst_region,
            "most_profitable_category": best_category
        }

    return await cache.get_or_set(
        metric="performance",
        from_date=from_date,
        to_date=to_date,
        ttl=600,
        fetch_func=fetch  
    )

@router.get("/region-performance",)
async def read_metrics(
    from_date: date,
    to_date: date,
    db: AsyncSession = Depends(get_db),
    redis = Depends(get_redis)
):

    cache = AnalyticsCache(redis)

    async def fetch():
        return await daily_analitics_crud.get_region_performance(
        db=db, 
        from_date=from_date, 
        to_date=to_date)

    return await cache.get_or_set(
        metric="region_performance",
        from_date=from_date,
        to_date=to_date,
        ttl=600,
        fetch_func=fetch
    )

@router.get("/marketing-insight")
async def marketing_insight(
    from_date: date,
    to_date: date,
    db: AsyncSession = Depends(get_db),
    redis = Depends(get_redis)
):

    cache = AnalyticsCache(redis)

    async def fetch():

        peak_days = await  daily_analitics_crud.peak_sales_days(db, from_date, to_date)
        promotion_products_list = await daily_analitics_crud.promotion_products(db, from_date, to_date)

        return {
            "peak_days": peak_days,
            "promotion_products_list": promotion_products_list,
        }

    return await cache.get_or_set(
        metric="marketing_insight",
        from_date=from_date,
        to_date=to_date,
        ttl=600,
        fetch_func=fetch
    )


@router.get("/sales-trends")
async def get_all_trends(
    from_date: date,
    to_date: date,
    db: AsyncSession = Depends(get_db),
    redis = Depends(get_redis)
):

    cache = AnalyticsCache(redis)

    async def fetch():
        monthly= await daily_analitics_crud.monthly_trend(db, from_date, to_date)
        weekday_weekend, payment =await daily_analitics_crud.weekday_vs_weekend(db, from_date, to_date)
        payment= await daily_analitics_crud.payment_distribution(db, from_date, to_date)
        
        return {
            "monthly_trend": monthly,
            "weekday_vs_weekend": weekday_weekend,
            "payment_distribution": payment
        }

    return await cache.get_or_set(
        metric="sales_trends",
        from_date=from_date,
        to_date=to_date,
        ttl=600,
        fetch_func=fetch   
    )

@router.post("/analytics/rebuild")
async def rebuild_analytics(
    db: AsyncSession = Depends(get_db)
):

    await daily_analitics_crud.rebuild_all_analytics(db)

    return {"status": "analytics rebuild completed"}



@router.get("/forecast")
async def forecast_sales(
    db: AsyncSession = Depends(get_db),
    params: Params = Depends()
):

    return await daily_analitics_crud.forecast_next_month_revenue(db)