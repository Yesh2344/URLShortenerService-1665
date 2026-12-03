import os
from pathlib import Path
from typing import Optional
# minor polish

from pydantic import BaseSettings, AnyUrl, Field, validator
from dotenv import load_dotenv

# Load .env if present
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    BASE_URL: AnyUrl = Field(..., env="BASE_URL")

    class Config:
        env_file = ".env"
        case_sensitive = True

    @validator("DATABASE_URL")
    def ensure_sqlite_path(cls, v: str) -> str:
        """Make relative SQLite paths absolute."""
        if v.startswith("sqlite:///") and not v.startswith("sqlite:////"):
            # Convert relative path to absolute
            path = v.replace("sqlite:///", "")
            absolute = os.path.abspath(path)
            return f"sqlite:///{absolute}"
        return v

settings = Settings()