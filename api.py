import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse

from sqlalchemy.orm import Session

from db import get_db
from schemas import URLCreate, URLResponse
from service import create_short_url, resolve_short_url

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/shorten", response_model=URLResponse, status_code=status.HTTP_201_CREATED)
def shorten_url(
    payload: URLCreate,
    db: Session = Depends(get_db),
):
    """
    Create a short URL from a given original URL.
    """
    try:
        result = create_short_url(
            db=db,
            original_url=payload.original_url,
            expires_in_days=payload.expires_in_days,
        )
        return URLResponse(**result)
    except Exception as exc:
        logger.exception("Failed to create short URL")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

@router.get("/{short_code}")
def redirect_short_url(short_code: str, db: Session = Depends(get_db)):
    """
    Resolve a short code and redirect to the original URL.
    """
    original = resolve_short_url(db, short_code)
    if not original:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found or expired",
        )
    return RedirectResponse(url=original, status_code=status.HTTP_302_FOUND)