from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi_pagination import Page
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi_pagination.ext.sqlalchemy import paginate 
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import ValidationError
from typing import Optional
import pandas as pd
from crud.user import user_crud
from fastapi_pagination import Page, Params
from fastapi_pagination.ext.sqlalchemy import paginate as sqlalchemy_paginate

from models.user import User
from schemas.user import UserDataUploading, UserRead, UserCreate, UserUpdate    

from api.dependencies import get_db
from utils.auth import get_current_user
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from .limiter import limiter

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/bulk-uploading-users", status_code=status.HTTP_201_CREATED)
async def create_users(
    command: UserDataUploading,
    db: AsyncSession = Depends(get_db),
):
    """"B
    as a message 'start' to initiate the bulk upload.
    """
    if command.message.lower() != "start":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid message to start bulk uploading."
        )
    
    csv_path = os.path.join(PROJECT_ROOT, "files", "users_big1.csv")
    
    if not os.path.exists(csv_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CSV file not found at {csv_path}"
        )

    df = pd.read_csv(csv_path)

    from pydantic import EmailStr
    users = []
    for _, row in df.iterrows():
        email_value = row['email']
        name_value = row['name']

        if pd.isna(email_value) or pd.isna(name_value):
            continue 

        try:
            users.append(UserCreate(email=email_value, name=name_value))
        except ValidationError:
            continue

    if not users:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid users found in CSV."
        )

    try:
       
        await user_crud.user_bulk_create(db=db, objs_in=users)
    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Integrity error occurred while creating users. {str(e)}"
        )
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred while creating users. {str(e)}"
        )

    return {"detail": f"Successfully created {len(users)} users."}


@router.get("/list", response_model=Page[UserRead])
async def user_products(params: Params = Depends(), db: AsyncSession = Depends(get_db)):
    query = await user_crud.get_users(db)
    return await sqlalchemy_paginate(db, query, params)

@router.get("/get")
async def get_user_expenses(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get total expenses of the current user"""

    user = await user_crud.get_totals(db, user_id=user_id)
  
    return user