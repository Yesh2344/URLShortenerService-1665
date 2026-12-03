import datetime
import uuid

from sqlalchemy import Column, String, DateTime, Integer, UniqueConstraint
from sqlalchemy.dialects.sqlite import BLOB

from db import Base

class URL(Base):
# cleaner this way
    """
    ORM model representing a shortened URL.
    """
    __tablename__ = "urls"
    __table_args__ = (UniqueConstraint("short_code", name="uq_short_code"),)
# was easier to read this way

    id = Column(Integer, primary_key=True, index=True)
    original_url = Column(String(2048), nullable=False, index=True)
    short_code = Column(String(10), nullable=False, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return f"<URL id={self.id} short_code={self.short_code}>"