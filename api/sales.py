from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi_pagination import Page
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi_pagination.ext.sqlalchemy import paginate 
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from models import Sales
from schemas.sales import SalesDataUploading, SalesCreate, SalesResponse, SalesUpdate

from fastapi_pagination import Page, Params
from fastapi_pagination.ext.sqlalchemy import paginate as sqlalchemy_paginate

from api.dependencies import get_db
from pydantic import ValidationError
import pandas as pd
import os
from crud.sales import sales_crud
from crud.product import product_crud

from .limiter import limiter

router = APIRouter(prefix="/orders", tags=["Orders"])

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@router.post("/bulk-uploading-sales", status_code=status.HTTP_201_CREATED)
async def bulk_upload_sales(
    command: SalesDataUploading,
    db: AsyncSession = Depends(get_db),
):
    """
    just send 'start' to create all datas
    """

    csv_path = os.path.join(PROJECT_ROOT, "files", "sales.csv")
    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Sales CSV not found.")

    df = pd.read_csv(csv_path)

    df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
    df = df.dropna(subset=['order_date'])

    product_result = await product_crud.get_all_id_cost_price(db=db)
    cost_map = {str(row.product_id): row.cost_price for row in product_result}

    df = df.drop_duplicates()
    df = df[(df['price'] > 0) & (df['quantity'] > 0)]

    df['revenue'] = df['price'] * df['quantity']
    
    df['cost_price'] = df['product_id'].astype(str).map(cost_map).fillna(0)
    
    df['profit'] = df['revenue'] - (df['cost_price'] * df['quantity'])

    final_df = df[[
        'order_id', 'customer_id', 'product_id', 'category', 
        'price', 'quantity', 'order_date', 'region', 
        'payment_type', 'revenue', 'profit'
    ]].copy()

    final_df['order_date'] = final_df['order_date'].dt.date

    sales_to_create = final_df.to_dict('records')

    try:
        if sales_to_create:
            await sales_crud.sales_bulk_create(db=db, data_list=sales_to_create)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return {"detail": f"Successfully processed {len(sales_to_create)} records."}

