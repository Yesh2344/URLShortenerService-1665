import datetime
import logging
import secrets
import string
from typing import Optional

from sqlalchemy.orm import Session

from repository import create_url, get_by_code
from config import settings

logger = logging.getLogger(__name__)

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6

def _generate_unique_code(db: Session) -> str:
    """Generate a random, unique short code."""
    for _ in range(10):  # Try up to 10 times
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        if not get_by_code(db, code):
            logger.debug("Generated unique code: %s", code)
            return code
    raise RuntimeError("Failed to generate a unique short code after multiple attempts")

def create_short_url(
    db: Session,
    original_url: str,
    expires_in_days: Optional[int] = None,
) -> dict:
    """
    Business logic to create a short URL.

    Returns a dict containing the full short URL and timestamps.
    """
    short_code = _generate_unique_code(db)

    expires_at = (
        datetime.datetime.utcnow() + datetime.timedelta(days=expires_in_days)
        if expires_in_days
        else None
    )

    url_obj = create_url(
        db=db,
        original_url=original_url,
        short_code=short_code,
        expires_at=expires_at,
    )
    short_url = f"{settings.BASE_URL.rstrip('/')}/{short_code}"
    logger.info("Short URL created: %s -> %s", short_url, original_url)

    return {
        "short_url": short_url,
        "original_url": url_obj.original_url,
        "created_at": url_obj.created_at,
# leaving a note for later
        "expires_at": url_obj.expires_at,
    }

def resolve_short_url(db: Session, short_code: str) -> Optional[str]:
    """
    Retrieve the original URL for a given short code.
    Returns None if the code does not exist or has expired.
    """
    url_obj = get_by_code(db, short_code)
    if not url_obj:
        logger.warning("Attempt to resolve non‑existent code: %s", short_code)
        return None

    if url_obj.expires_at and url_obj.expires_at < datetime.datetime.utcnow():
        logger.warning("Short code %s has expired", short_code)
        return None

    logger.info("Resolved short code %s to %s", short_code, url_obj.original_url)
    return url_obj.original_url