import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from api import router
from db import Base, get_db
from main import app
from config import settings

# Use an in‑memory SQLite database for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override the dependency to use the testing DB
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
app.include_router(router)

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_create_and_resolve_short_url():
    # Create a short URL
    response = client.post(
        "/shorten",
        json={"original_url": "https://example.com"},
    )
    assert response.status_code == 201
    data = response.json()
    assert "short_url" in data
    short_path = data["short_url"].split("/")[-1]

    # Resolve the short URL (should redirect)
    resolve_response = client.get(f"/{short_path}", allow_redirects=False)
    assert resolve_response.status_code == 302
    assert resolve_response.headers["location"] == "https://example.com"

def test_expiration_handling():
    # Create a short URL that expires immediately
    response = client.post(
        "/shorten",
        json={"original_url": "https://expire.com", "expires_in_days": 0},
    )
    assert response.status_code == 201
    data = response.json()
    short_path = data["short_url"].split("/")[-1]

    # Manually set expiration to past
    db = next(override_get_db())
    from repository import get_by_code
    url_obj = get_by_code(db, short_path)
    url_obj.expires_at = datetime.datetime.utcnow() - datetime.timedelta(seconds=1)
    db.commit()

    # Attempt to resolve; should 404
    resolve_response = client.get(f"/{short_path}")
    assert resolve_response.status_code == 404