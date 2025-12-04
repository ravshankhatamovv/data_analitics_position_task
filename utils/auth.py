from os import getenv

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from redis import StrictRedis
from schemas.base import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

ALGORITHM = "HS256"
SECRET_KEY = getenv("SECRET_KEY")
# SECRET_KEY = getenv("DJANGO_SECRET_KEY")
REDIS_HOST = getenv("REDIS_HOST")
REDIS_PORT = getenv("REDIS_PORT")
redis_client = StrictRedis(host=REDIS_HOST, port=REDIS_PORT, db=1)
EXPIRED_REFRESH_TOKENS_SET = "blacklist"

EXPIRED_SIGNATURE_ERROR_MESSAGE = "Signature has expired."
TOKEN_ERROR_MESSAGE = "Invalid token"
NO_TRACK_MESSAGE = "Wrong track ID"

from sqlalchemy.ext.asyncio import AsyncSession
from db.db import get_db
from jose import jwt, JWTError  # JWTError ni import qilish kerak
credentials_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


security = HTTPBearer()


async def get_current_user(
    db_session: AsyncSession = Depends(get_db),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    from crud.user import user_crud as crud_user
    """Returns current user from JWT token"""
    token = credentials.credentials 


    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("id")
        phone_number: str = payload.get("phone_number")
        # if phone_number is None or device_id is None:
        #     raise credentials_exception
        token_data = TokenData(phone_number=phone_number)
    except JWTError:
        raise credentials_exception
    user = await crud_user.get(db_session, item_id=user_id)

    if user is None:
        raise credentials_exception
    
    return {"id":user_id, "phone_number":phone_number, "user_type":user.user_type}


async def get_current_user_from_token(token: str, 
                                          db_session: AsyncSession = Depends(get_db),
                                          ):
    from crud.user import user_crud as crud_user
    """Manual token check for cases where token is passed via query param."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("id")
        phone_number: str = payload.get("phone_number")
        # if phone_number is None or device_id is None:
        #     raise credentials_exception
        token_data = TokenData(phone_number=phone_number)
    except JWTError:
        raise credentials_exception
    user = await crud_user.get(db_session, item_id=user_id)

    if user is None:
        raise credentials_exception
    
    return {"id":user_id, "phone_number":phone_number, "user_type":user.user_type}
