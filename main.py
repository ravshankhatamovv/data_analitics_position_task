import os
import asyncio
import json
import logging
from typing import Dict, List

from fastapi_pagination import add_pagination

from api_metadata import APIDocuments
from fastapi import  Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
import secrets
from db.session import get_or_create_engine, dispose_engine
import sentry_sdk
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import redis.asyncio as redis

CELERY_BROKER_URL = "redis://redis-cache-task:6379/0"


class RedisClient:

    def __init__(self):
        self.client = None

    async def connect(self):
        if not self.client:
            self.client = redis.from_url(
                CELERY_BROKER_URL,
                decode_responses=True
            )

        return self.client


redis_client = RedisClient()


from api.analitcs import router as analitcs_router
from api.sales import router as order_router
from api.product import router as product_router

from dotenv import load_dotenv

load_dotenv()
from os import getenv

from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError
import re
from api.limiter import limiter
import sentry_sdk

ALGORITHM = "HS256"
SECRET_KEY = getenv("SECRET_KEY")
REDIS_HOST = getenv("REDIS_HOST")
NOTIFICATION_SERVICE_DSN = os.getenv("NOTIFICATION_SERVICE_DSN")

sentry_sdk.init(
    dsn=NOTIFICATION_SERVICE_DSN,
    # Set traces_sample_rate to 1.0 to capture 100%
    # of transactions for performance monitoring.
    traces_sample_rate=1.0,
)

app = FastAPI(
    title=APIDocuments.title,
    description=APIDocuments.description,
    version=APIDocuments.version,
    docs_url=None, redoc_url=None

)

@app.exception_handler(IntegrityError)
async def sqlalchemy_integrity_error_handler(request: Request, exc: IntegrityError):
    # Default message
    message = "Database integrity error."

    # Duplicate (unique constraint) error
    if "duplicate key" in str(exc.orig):
        field = re.findall(r'Key \((.*?)\)=', str(exc.orig))
        if field:
            message = f"The value for '{field[0]}' already exists."
        else:
            message = "This value already exists."

    # NOT NULL violation
    elif "null value" in str(exc.orig):
        field = re.findall(r"null value in column \"(.*?)\"", str(exc.orig))
        if field:
            message = f"The field '{field[0]}' is required and cannot be null."
        else:
            message = "A required field is missing."

    # Foreign key violation
    elif "foreign key constraint" in str(exc.orig):
        message = "The referenced object does not exist."

    return JSONResponse(
        status_code=400,
        content={"error": message}
    )

@app.exception_handler(OperationalError)
async def sqlalchemy_operational_error_handler(request: Request, exc: OperationalError):
    return JSONResponse(
        status_code=500,
        content={"error": "A database operational error occurred."}
    )

# from utils.auth import get_current_user

# @app.get("/docs", include_in_schema=False)
# async def get_documentation(user: dict = Depends(get_current_user)):
#     from fastapi.openapi.docs import get_swagger_ui_html
#     return get_swagger_ui_html(openapi_url="/openapi.json", title="Secure Docs")

"""
this for rate limiting to each endpoints
"""

app.state.limiter = limiter 
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)


origins = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# app.include_router(api.router)
app.include_router(analitcs_router, prefix="/api")
app.include_router(order_router, prefix="/api")
app.include_router(product_router, prefix="/api")

add_pagination(app)
security = HTTPBasic()


USERNAME = getenv("USERNAME", "")
PASSWORD = getenv("PASSWORD", "")

def check_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, USERNAME)
    correct_password = secrets.compare_digest(credentials.password, PASSWORD)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username



@app.get("/docs", include_in_schema=False)
def custom_swagger_ui(credentials: HTTPBasicCredentials = Depends(check_credentials)):
    return get_swagger_ui_html(openapi_url="/openapi.json", title="Secure API Docs")


@app.get("/redoc", include_in_schema=False)
def custom_redoc(credentials: HTTPBasicCredentials = Depends(check_credentials)):
    return get_redoc_html(openapi_url="/openapi.json", title="Secure API Redoc")