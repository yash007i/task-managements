import pytest
from httpx import AsyncClient, ASGITransport
from src.main import app


# Registration Tests
@pytest.mark.asyncio
async def test_register_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/auth/register", json={
            "username": "john",
            "email": "john@example.com",
            "password": "password123"
        })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "john@example.com"
    assert data["username"] == "john"
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_register_hashed_password_not_leaked():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/auth/register", json={
            "username": "john",
            "email": "john@example.com",
            "password": "password123"
        })
    assert "hashed_password" not in response.json()
    assert "password" not in response.json()


@pytest.mark.asyncio
async def test_register_duplicate_email():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post("/auth/register", json={
            "username": "john",
            "email": "john@example.com",
            "password": "password123"
        })
        response = await client.post("/auth/register", json={
            "username": "john2",
            "email": "john@example.com",
            "password": "password123"
        })
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]


@pytest.mark.asyncio
async def test_register_duplicate_username():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post("/auth/register", json={
            "username": "john",
            "email": "john@example.com",
            "password": "password123"
        })
        response = await client.post("/auth/register", json={
            "username": "john",
            "email": "john2@example.com",
            "password": "password123"
        })
    assert response.status_code == 400
    assert "Username already taken" in response.json()["detail"]


@pytest.mark.asyncio
async def test_register_invalid_email():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/auth/register", json={
            "username": "john",
            "email": "not-an-email",
            "password": "password123"
        })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_short_password():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/auth/register", json={
            "username": "john",
            "email": "john@example.com",
            "password": "123"
        })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_missing_fields():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/auth/register", json={
            "username": "john"
        })
    assert response.status_code == 422


# Login Tests
@pytest.mark.asyncio
async def test_login_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post("/auth/register", json={
            "username": "john",
            "email": "john@example.com",
            "password": "password123"
        })
        response = await client.post("/auth/login", data={
            "username": "john@example.com",
            "password": "password123"
        })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post("/auth/register", json={
            "username": "john",
            "email": "john@example.com",
            "password": "password123"
        })
        response = await client.post("/auth/login", data={
            "username": "john@example.com",
            "password": "wrongpassword"
        })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_wrong_email():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/auth/login", data={
            "username": "nobody@example.com",
            "password": "password123"
        })
    assert response.status_code == 401

# Get user test
@pytest.mark.asyncio
async def test_get_me_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post("/auth/register", json={
            "username": "john",
            "email": "john@example.com",
            "password": "password123"
        })
        login = await client.post("/auth/login", data={
            "username": "john@example.com",
            "password": "password123"
        })
        token = login.json()["access_token"]
        response = await client.get("/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 200
    assert response.json()["email"] == "john@example.com"


@pytest.mark.asyncio
async def test_get_me_no_token():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_invalid_token():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/auth/me", headers={
            "Authorization": "Bearer invalidtoken123"
        })
    assert response.status_code == 401