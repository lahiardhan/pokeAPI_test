"""
Basic tests for Pokemon Ability API
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Use in-memory SQLite for testing
test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestSession = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)


def get_test_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = get_test_db
    
    with TestClient(app) as c:
        yield c
    
    Base.metadata.drop_all(bind=test_engine)
    app.dependency_overrides.clear()


def test_home(client):
    """Test home endpoint"""
    resp = client.get("/")
    assert resp.status_code == 200
    assert "message" in resp.json()


def test_health(client):
    """Test health check"""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_fetch_ability(client):
    """Test fetching an ability"""
    resp = client.post("/pokemon-ability", json={
        "pokemon_ability_id": "1"
    })
    assert resp.status_code == 200
    
    data = resp.json()
    assert "raw_id" in data
    assert "user_id" in data
    assert "returned_entries" in data
    assert "pokemon_list" in data


def test_fetch_with_custom_ids(client):
    """Test with custom raw_id and user_id"""
    resp = client.post("/pokemon-ability", json={
        "raw_id": "test123456789",
        "user_id": "9999999",
        "pokemon_ability_id": "1"
    })
    assert resp.status_code == 200
    
    data = resp.json()
    assert data["raw_id"] == "test123456789"
    assert data["user_id"] == "9999999"


def test_invalid_ability(client):
    """Test with invalid ability ID"""
    resp = client.post("/pokemon-ability", json={
        "pokemon_ability_id": "99999"
    })
    assert resp.status_code == 404


def test_get_entries_empty(client):
    """Test getting entries when empty"""
    resp = client.get("/entries")
    assert resp.status_code == 200
    assert resp.json()["count"] == 0


def test_get_entries_after_insert(client):
    """Test getting entries after inserting"""
    # Insert first
    client.post("/pokemon-ability", json={"pokemon_ability_id": "1"})
    
    # Then get
    resp = client.get("/entries")
    assert resp.status_code == 200
    assert resp.json()["count"] > 0
