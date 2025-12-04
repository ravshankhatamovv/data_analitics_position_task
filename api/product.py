from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi_pagination import Page
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi_pagination.ext.sqlalchemy import paginate 
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from models import Product
from schemas.product import ProductDataUploading, ProductRead, ProductCreate, ProductUpdate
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
    as a message 'start' to initiate the bulk upload.
    """ 

    if command.message.lower() != "start":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid message to start bulk uploading."
        )
    
    csv_path = os.path.join(PROJECT_ROOT, "files", "products_big1.csv")
    
    if not os.path.exists(csv_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CSV file not found at {csv_path}"
        )

    df = pd.read_csv(csv_path)

    from pydantic import EmailStr
    products = []
    for _, row in df.iterrows():
        price_value = row['price']
        name_value = row['name']

        if pd.isna(price_value) or pd.isna(name_value):
            continue 

        try:
            products.append(ProductCreate(price=price_value, name=name_value))
        except ValidationError:
            continue

    if not products:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid producs found in CSV."
        )

    try:
       
        await product_crud.product_bulk_create(db=db, objs_in=products)
    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Integrity error occurred while creating products. {str(e)}"
        )
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred while creating products. {str(e)}"
        )

    return {"detail": f"Successfully created {len(products)} products."}


@router.get("/list", response_model=Page[ProductRead])
async def read_products(params: Params = Depends(), db: AsyncSession = Depends(get_db)):
    query = await product_crud.get_products(db)
    return await sqlalchemy_paginate(db, query, params)
