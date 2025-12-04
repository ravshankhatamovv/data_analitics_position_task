from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi_pagination import Page
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi_pagination.ext.sqlalchemy import paginate 
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from models import Order
from schemas.order import OrderDataUploading, OrderRead, OrderCreate, OrderUpdate 

from fastapi_pagination import Page, Params
from fastapi_pagination.ext.sqlalchemy import paginate as sqlalchemy_paginate

from api.dependencies import get_db
from pydantic import ValidationError
import pandas as pd
import os
from crud.order import order_crud
from .limiter import limiter

router = APIRouter(prefix="/orders", tags=["Orders"])

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@router.post("/bulk-uploading-orders", status_code=status.HTTP_201_CREATED)
async def create_orders(
    command: OrderDataUploading,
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
    
    csv_path = os.path.join(PROJECT_ROOT, "files", "orders_big1.csv")
    
    if not os.path.exists(csv_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CSV file not found at {csv_path}"
        )

    df = pd.read_csv(csv_path)

    from pydantic import EmailStr
    orders = []
    for _, row in df.iterrows():
        quantity_value = row['quantity']
        user_id = row['user_id']
        product_id = row['product_id']

        if pd.isna(quantity_value) or pd.isna(user_id) or pd.isna(product_id):
            continue 

        try:
            orders.append(OrderCreate(quantity=quantity_value, user_id=user_id, product_id=product_id))
        except ValidationError:
            continue

    if not orders:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid products found in CSV."
        )

    try:
       
        await order_crud.order_bulk_create(db=db, objs_in=orders, batch_size=500)
    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Integrity error occurred while creating orders. {str(e)}"
        )
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred while creating orders. {str(e)}"
        )

    return {"detail": f"Successfully created {len(orders)} orders."}




@router.get("/list", response_model=Page[OrderRead])
async def read_orders(params: Params = Depends(), db: AsyncSession = Depends(get_db)):
    query = await order_crud.get_orders(db)
    return await sqlalchemy_paginate(db, query, params)