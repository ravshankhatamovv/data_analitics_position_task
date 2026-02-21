from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi_pagination import Page
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi_pagination.ext.sqlalchemy import paginate 
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from models import Product
from schemas.product import ProductDataUploading, ProductResponse, ProductCreate, ProductUpdate
from api.dependencies import get_db
from crud.product import product_crud
from pydantic import ValidationError
import pandas as pd
import os
from fastapi_pagination import Page, Params
from fastapi_pagination.ext.sqlalchemy import paginate as sqlalchemy_paginate

from .limiter import limiter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/bulk-uploading-products", status_code=status.HTTP_201_CREATED)
async def create_products(
    command: ProductDataUploading,
    db: AsyncSession = Depends(get_db),
):
    """
    just send 'start' to create all datas
    """
    if command.message.lower() != "start":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid message to start bulk uploading."
        )
    
    csv_path = os.path.join(PROJECT_ROOT, "files", "products.csv")
    
    if not os.path.exists(csv_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CSV file not found.")
    # --- DATA READING  ---
    df = pd.read_csv(csv_path)

    # --- DATA CLEANING  ---
    df = df.drop_duplicates(subset=['product_id'], keep='first')

    required_columns = ['product_id', 'product_name', 'cost_price', 'category']
    df = df.dropna(subset=required_columns)

    initial_count = len(df)
    df = df[df['cost_price'] > 0]
    
    df['category'] = df['category'].fillna('Other')

    if not df.empty:
        mean_price = df['cost_price'].mean()
        df = df[df['cost_price'] < (mean_price * 100)] 

    if df.empty:
        raise HTTPException(status_code=400, detail="No valid products left after cleaning.")

    # --- BULK PREPARATION ---

    products_to_create = []
    for _, row in df.iterrows():
        products_to_create.append({
            "product_id": str(row['product_id']),
            "product_name": str(row['product_name']),
            "cost_price": float(row['cost_price']),
            "category": str(row['category']),
            "is_active": True
        })

    # --- DATABASE OPERATIONS ---

    try:
        await product_crud.product_bulk_create(db=db, objs_in=products_to_create)
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=f"Database error: {str(e)}")

    return {
        "detail": "Cleaning and upload successful",
        "stats": {
            "total_read": initial_count,
            "successfully_uploaded": len(products_to_create),
            "removed_invalid": initial_count - len(products_to_create)
        }
    }
