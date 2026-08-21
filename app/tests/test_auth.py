import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import Base, get_db

# Create a test database engine
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override the get_db dependency to use the test database
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Apply the override
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app=app)

@pytest.fixture(autouse=True)
def setup_database():
    # Create the database tables before each test
    Base.metadata.create_all(bind=engine)
    yield
    # Drop the database tables after each test
    Base.metadata.drop_all(bind=engine)

def test_register():
    response = client.post(
        "api/v1/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPassword123",
            "full_name": "Test User",
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["username"] == "testuser"

def test_login():
    # First, register a user to test login
    client.post(
        "api/v1/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPassword123",
            "full_name": "Test User",
        }        
    )

    # Now, test the login endpoint
    response = client.post(
        "api/v1/auth/login",
        data={
            "username": "testuser",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

def test_protected_endpoint():
    #Create a user and log in to get the access token
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPassword123",
            "full_name": "Test User",
        }
    )

    login_response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "testuser",
            "password": "TestPassword123"
        }
    )
    token = login_response.json()["access_token"]

    # Access the protected endpoint with the token
    response = client.get(
        "/api/v1/protected/user-only",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["user"] == "testuser"

def test_invalid_token():
    # Access the protected endpoint with an invalid token
    response = client.get(
        "/api/v1/protected/user-only",
        headers={"Authorization": "Bearer invalidtoken"}
    )
    assert response.status_code == 401