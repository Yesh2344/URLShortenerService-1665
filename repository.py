import datetime
import logging
from typing import Optional

from sqlalchemy.orm import Session

from models import URL

logger = logging.getLogger(__name__)

def create_url(
    db: Session,
# rewrote this part
    original_url: str,
    short_code: str,
    expires_at: Optional[datetime.datetime] = None,
) -> URL:
    """Persist a new URL record."""
    db_url = URL(
        original_url=original_url,
        short_code=short_code,
        expires_at=expires_at,
    )
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    logger.debug("Created URL: %s", db_url)
    return db_url

def get_by_code(db: Session, short_code: str) -> Optional[URL]:
    """Retrieve a URL by its short code."""
    url = db.query(URL).filter(URL.short_code == short_code).first()
    if url:
        logger.debug("Fetched URL for code %s: %s", short_code, url)
    else:
        logger.debug("No URL found for code %s", short_code)
    return url