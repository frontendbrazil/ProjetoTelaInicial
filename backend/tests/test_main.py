import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app import crud, schemas
from backend.app.database import Base
from backend.app.main import app
from backend.app.deps import get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_erp.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)

Base.metadata.create_all(bind=engine)

@pytest.fixture(autouse=True)
def seed_admin():
    db = TestingSessionLocal()
    try:
        if not crud.get_user_by_username(db, "admin"):
            crud.create_user(db, schemas.UserCreate(username="admin", password="admin123"), role="admin")
        yield
    finally:
        db.close()


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_create_and_login_user():
    response = client.post("/api/token", data={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_read_products_without_token():
    response = client.get("/api/products")
    assert response.status_code == 401


def test_summary_with_token():
    token_resp = client.post("/api/token", data={"username": "admin", "password": "admin123"})
    token = token_resp.json()["access_token"]
    response = client.get("/api/summary", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["products"] == 0
