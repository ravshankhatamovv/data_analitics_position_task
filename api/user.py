from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi_pagination import Page
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi_pagination.ext.sqlalchemy import paginate 
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import ValidationError
from typing import Optional
import pandas as pd

from fastapi_pagination import Page, Params
from fastapi_pagination.ext.sqlalchemy import paginate as sqlalchemy_paginate

from api.dependencies import get_db
from utils.auth import get_current_user
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from .limiter import limiter
router = APIRouter(prefix="/users", tags=["Users"])

