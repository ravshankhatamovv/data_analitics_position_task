from sqlalchemy import update, func
from crud.base import CRUDBase
from models import AnalyticsDaily, Sales
from schemas.daily_analitics import AnalyticsBase, AnalyticsCreate, AnalyticsRead , AnalyticsUpdate
from typing import Optional, TypeVar, Literal
from fastapi import (
    HTTPException,
    status
)
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from sqlalchemy import asc, desc, select, delete, case
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import Base
from sqlalchemy.sql import and_, text
from sqlalchemy.orm import joinedload, selectinload 
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from typing import Optional, TypeVar, Literal, List
from sqlalchemy import insert
from datetime import date

BASE_URL = "/api/"
ModelType = TypeVar("ModelType", bound=Base)


class CRUDDailyAnalitics(CRUDBase[AnalyticsDaily, AnalyticsCreate, AnalyticsUpdate]):

    async def rebuild_one_day(self, db: AsyncSession, target_date: date):

        # 1. Old data delete
        await db.execute(
            delete(AnalyticsDaily).where(
                AnalyticsDaily.date == target_date
            )
        )

        # 2. Fresh aggregation
        result = await db.execute(
            select(
                Sales.order_date,
                Sales.region,
                Sales.category,
                Sales.product_id,
                Sales.payment_type,
                func.sum(Sales.revenue),
                func.sum(Sales.profit),
                func.sum(Sales.quantity),
            )
            .where(Sales.order_date == target_date)
            .group_by(
                Sales.order_date,
                Sales.region,
                Sales.category,
                Sales.product_id,
                Sales.payment_type
            )
        )

        rows = result.all()

        for row in rows:
            db.add(
                AnalyticsDaily(
                    date=row[0],
                    region=row[1],
                    category=row[2],
                    product_id=row[3],
                    payment_type=row[4],
                    total_revenue=row[5],
                    total_profit=row[6],
                    total_quantity=row[7],
                )
            )

        await db.commit()



    async def rebuild_all_analytics(self, db: AsyncSession):

        # Optional: clear old analytics data
        await db.execute(delete(AnalyticsDaily))

        query = await db.execute(
            select(
                Sales.order_date.label("date"),
                Sales.region,
                Sales.category,
                Sales.product_id,
                Sales.payment_type,

                func.sum(Sales.revenue).label("total_revenue"),
                func.sum(Sales.profit).label("total_profit"),
                func.sum(Sales.quantity).label("total_quantity")
            )
            .group_by(
                Sales.order_date,
                Sales.region,
                Sales.category,
                Sales.product_id,
                Sales.payment_type
            )
        )

        rows = query.all()

        analytics_rows = [
            AnalyticsDaily(
                date=r.date,
                region=r.region,
                category=r.category,
                product_id=r.product_id,
                payment_type=r.payment_type,
                total_revenue=r.total_revenue,
                total_profit=r.total_profit,
                total_quantity=r.total_quantity
            )
            for r in rows
        ]

        db.add_all(analytics_rows)
        await db.commit()

    async def top_10_products(self, db, from_date, to_date):

        result = await db.execute(
            select(
                AnalyticsDaily.product_id,
                func.sum(AnalyticsDaily.total_revenue).label("revenue")
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by(AnalyticsDaily.product_id)
            .order_by(desc("revenue"))
            .limit(10)
        )

        rows = result.all()

        return [
            {"product_id": r[0], "revenue": round(float(r[1]), 2)}
            for r in rows
        ]

    async def worst_region(self, db, from_date, to_date):

        revenue_sum = func.sum(AnalyticsDaily.total_revenue).label("revenue")

        result = await db.execute(
            select(
                AnalyticsDaily.region,
                revenue_sum
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by(AnalyticsDaily.region)
            .order_by(revenue_sum.asc())
            .limit(1)
        )

        row = result.first()

        if not row:
            return None

        return {
            "region": row[0],
            "revenue": round(float(row[1]),2)
        }

    async def most_profitable_category(self, db, from_date, to_date):

        profit_sum = func.sum(AnalyticsDaily.total_profit).label("profit")

        result = await db.execute(
            select(
                AnalyticsDaily.category,
                profit_sum
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by(AnalyticsDaily.category)
            .order_by(profit_sum.desc())
            .limit(1)
        )

        row = result.first()

        if not row:
            return None

        return {
            "category": row[0],
            "profit": round(float(row[1]), 2)
        }
        
    async def get_region_performance(self, db, from_date, to_date):

        result = await db.execute(
            select(
                AnalyticsDaily.region,
                func.sum(AnalyticsDaily.total_revenue).label("revenue"),
                func.sum(AnalyticsDaily.total_profit).label("profit")
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by(AnalyticsDaily.region)
            .order_by(func.sum(AnalyticsDaily.total_revenue).desc())
        )

        rows = result.all()

        return [
            {
                "region": row[0],
                "revenue": round(float(row[1] or 0),2 ),
                "profit": round(float(row[2] or 0), 2)
            }
            for row in rows
        ]

    async def monthly_trend(self, db, from_date, to_date):

        month_expr = func.date_trunc("month", AnalyticsDaily.date)

        result = await db.execute(
            select(
                month_expr.label("month"),
                func.sum(AnalyticsDaily.total_revenue).label("revenue")
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by(month_expr)
            .order_by(month_expr)
        )

        rows = result.all()

        return [
            {
                "month": r[0].strftime("%Y-%m"),
                "revenue": round(float(r[1]), 2)
            }
            for r in rows
        ]


    async def weekday_vs_weekend(self, db, from_date, to_date):

        day_type = case(
            (
                func.extract("isodow", AnalyticsDaily.date).in_([6, 7]),
                "Weekend"
            ),
            else_="Weekday"
        )

        revenue_sum = func.sum(AnalyticsDaily.total_revenue)

        result = await db.execute(
            select(
                day_type.label("day_type"),
                revenue_sum.label("revenue")
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by(day_type)
        )

        rows = result.all()

        return [
            {
                "day_type": row[0],
                "revenue": round(float(row[1] or 0), 2)
            }
            for row in rows
        ]

    async def payment_distribution(self, db, from_date, to_date):

        revenue_sum = func.sum(AnalyticsDaily.total_revenue)

        result = await db.execute(
            select(
                AnalyticsDaily.payment_type,
                revenue_sum.label("revenue")
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by(AnalyticsDaily.payment_type)
            .order_by(revenue_sum.desc())
        )

        rows = result.all()

        return [
            {"payment_type": r[0], "revenue": round(float(r[1]))}
            for r in rows
        ]

    async def get_metrics(self, db, from_date, to_date):

        result = await db.execute(
            select(
                func.sum(AnalyticsDaily.total_revenue),
                func.sum(AnalyticsDaily.total_profit),
                func.sum(AnalyticsDaily.total_quantity)
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
        )

        revenue, profit, quantity = result.first()

        revenue = revenue or 0
        profit = profit or 0

        return {
            "total_revenue": round(float(revenue),2),
            "total_profit": round(float(profit), 2),
            "profit_margin": round((profit / revenue) * 100, 2) if revenue else 0,
            "total_quantity": int(quantity or 0),
        }



    async def forecast_next_month_revenue(self, db):

        result = await db.execute(
            select(
                func.date_trunc("month", AnalyticsDaily.date).label("month"),
                func.sum(AnalyticsDaily.total_revenue).label("revenue")
            )
            .group_by("month")
            .order_by("month")
        )

        rows = result.all()

        if len(rows) < 3:
            return {"forecast": None}

        df = pd.DataFrame(rows, columns=["month", "revenue"])

        df["time_index"] = np.arange(len(df))

        X = df[["time_index"]]
        y = df["revenue"]

        model = LinearRegression()
        model.fit(X, y)

        next_index = np.array([[len(df)]])
        forecast_value = model.predict(next_index)[0]

        return {
            "forecast_next_month_revenue": round(float(forecast_value), 2)
        }

    async def peak_sales_days(self, db, from_date, to_date):

        result = await db.execute(
            select(
                func.extract("dow", AnalyticsDaily.date).label("day_of_week"),
                func.sum(AnalyticsDaily.total_revenue).label("revenue")
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by("day_of_week")
            .order_by(desc("revenue"))
        )

        rows = result.all()

        day_map = {
            0: "Sunday",
            1: "Monday",
            2: "Tuesday",
            3: "Wednesday",
            4: "Thursday",
            5: "Friday",
            6: "Saturday"
        }

        return [
            {
                "day": day_map.get(int(r[0]), "Unknown"),
                "revenue": round(float(r[1] or 0), 2)
            }
            for r in rows
        ]

    async def promotion_products(self, db, from_date, to_date):

        revenue_rank = func.sum(AnalyticsDaily.total_revenue).label("revenue")
        profit_rank = func.sum(AnalyticsDaily.total_profit).label("profit")
        qty_rank = func.sum(AnalyticsDaily.total_quantity).label("qty")

        result = await db.execute(
            select(
                AnalyticsDaily.product_id,
                revenue_rank,
                profit_rank,
                qty_rank
            )
            .where(AnalyticsDaily.date.between(from_date, to_date))
            .group_by(AnalyticsDaily.product_id)
            .order_by(
                revenue_rank.desc(),
                profit_rank.desc()
            )
            .limit(10)
        )

        rows = result.all()

        return [
            {
                "product_id": r[0],
                "revenue": round(float(r[1] or 0), 2),
                "profit": round(float(r[2] or 0), 2),
                "quantity": int(r[3] or 0)
            }
            for r in rows
        ]
daily_analitics_crud: CRUDDailyAnalitics = CRUDDailyAnalitics(AnalyticsDaily)
