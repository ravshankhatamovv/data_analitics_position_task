import os
import random
import string
from datetime import date, datetime, timedelta
from jose import ExpiredSignatureError, JWTError, jwt



SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 1 
REFRESH_TOKEN_EXPIRE_DAYS = 7

def random_3_char_string():
    alphabet = string.ascii_lowercase
    return "".join(random.choices(alphabet, k=3))

async def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """Returns access token using given data and timedelta"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire})
    salt = random_3_char_string()
    to_encode.update({"salt": salt})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Function to create a refresh token"""
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"remember_me": True})
    to_encode.update({"exp": expire})
    salt = random_3_char_string()
    to_encode.update({"salt": salt})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def decode_refresh_token(token: str):
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
