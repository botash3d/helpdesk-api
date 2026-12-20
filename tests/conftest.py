import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.main import app, get_db
from app.models import User
from app.security import hash_password

load_dotenv()
import app.services.notifications as notifications_module

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL not set — check your .env")

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)
@pytest.fixture(autouse=True)
def patch_notifications_session():
    """
    send_notification() opens its own DB session via SessionLocal(),
    independent of FastAPI's dependency injection — so it normally
    points at the real dev DB even during tests. Redirect it to the
    test DB for every test automatically.
    """
    notifications_module.SessionLocal = TestingSessionLocal

@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    session=TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope='function')
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db]=override_get_db
    from fastapi.testclient import TestClient
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def test_user(db_session):
    user = User(name="Test User",email="test@example.com",hashed_password=hash_password("pass123"))
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return {
            "id":user.id,
            "name":user.name,
            "email":user.email,
            "role":user.role
        }