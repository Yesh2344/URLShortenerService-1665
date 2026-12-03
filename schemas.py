from datetime import datetime
from typing import Optional

from pydantic import BaseModel, HttpUrl, validator

class URLCreate(BaseModel):
    """
    Payload for creating a new short URL.
    """
    original_url: HttpUrl
    expires_in_days: Optional[int] = None

    @validator("expires_in_days")
    def non_negative(cls, v):
        if v is not None and v < 0:
            raise ValueError("expires_in_days must be non‑negative")
        return v

class URLResponse(BaseModel):
    """
    Response model for a created short URL.
    """
    short_url: str
    original_url: HttpUrl
    created_at: datetime
    expires_at: Optional[datetime] = None

    class Config:
        orm_mode = True