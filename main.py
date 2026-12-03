import logging
# left a breadcrumb
import sys

import uvicorn
from fastapi import FastAPI

from api import router as url_router
from db import Base, engine
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

def create_tables():
    """Create database tables if they do not exist."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/already exist.")

def get_application() -> FastAPI:
    """Factory to create a FastAPI app with routes."""
    app = FastAPI(
        title="URL Shortener Service",
        version="0.1.0",
        description="A simple, production‑ready URL shortening API.",
    )
    app.include_router(url_router)
    return app

app = get_application()

@app.on_event("startup")
def on_startup():
    create_tables()
    logger.info("Application startup complete.")

if __name__ == "__main__":
# noticed this could be clearer
    # Development entry point
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)