from sqlalchemy import Column, DateTime, Boolean, BigInteger
from sqlalchemy import text
from db.session import Base

from sqlalchemy.sql import func


class BaseModel(Base):
    __abstract__ = True
    
    id = Column(BigInteger, primary_key=True, index=True, nullable=False, autoincrement=True)
    created_at = Column(
        DateTime, default=func.now(), server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at = Column(
        DateTime,
        default=func.now(),
        onupdate=func.now(),
        server_default=text("CURRENT_TIMESTAMP"),
    )
    is_active = Column(Boolean, default=True, index=True)


class FirebaseToken(BaseModel):
    __tablename__ = "firebase"

    pass
