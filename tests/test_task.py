import pytest
from httpx import AsyncClient, ASGITransport
from src.main import app


# ─────────────────────────────────────────
# HELPER
# ─────────────────────────────────────────

async def register_and_login(client, email, username):
    await client.post("/auth/register", json={
        "username": username,
        "email": email,
        "password": "password123"
    })
    response = await client.post("/auth/login", data={
        "username": email,
        "password": "password123"
    })
    return response.json()["access_token"]


# Create task tests
@pytest.mark.asyncio
async def test_create_task_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        response = await client.post("/tasks/", json={
            "title": "Buy groceries",
            "description": "Milk, eggs, bread",
            "priority": "high",
            "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy groceries"
    assert data["priority"] == "high"
    assert data["status"] == "todo"
    assert "id" in data
    assert "owner_id" in data


@pytest.mark.asyncio
async def test_create_task_without_token():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/tasks/", json={
            "title": "Buy groceries",
            "priority": "high",
            "status": "todo"
        })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_task_invalid_token():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/tasks/", json={
            "title": "Buy groceries",
            "priority": "high",
            "status": "todo"
        }, headers={"Authorization": "Bearer faketoken"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_task_missing_title():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        response = await client.post("/tasks/", json={
            "priority": "high",
            "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_task_invalid_priority():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        response = await client.post("/tasks/", json={
            "title": "Test task",
            "priority": "urgent",
            "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 422


# Get all tasks tests
@pytest.mark.asyncio
async def test_get_all_tasks():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        await client.post("/tasks/", json={
            "title": "Task 1", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        await client.post("/tasks/", json={
            "title": "Task 2", "priority": "high", "status": "done"
        }, headers={"Authorization": f"Bearer {token}"})
        response = await client.get("/tasks/", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_get_tasks_filter_by_status():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        await client.post("/tasks/", json={
            "title": "Todo task", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        await client.post("/tasks/", json={
            "title": "Done task", "priority": "low", "status": "done"
        }, headers={"Authorization": f"Bearer {token}"})
        response = await client.get("/tasks/?status=todo", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 200
    assert all(t["status"] == "todo" for t in response.json())


@pytest.mark.asyncio
async def test_get_tasks_filter_by_priority():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        await client.post("/tasks/", json={
            "title": "High task", "priority": "high", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        await client.post("/tasks/", json={
            "title": "Low task", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        response = await client.get("/tasks/?priority=high", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 200
    assert all(t["priority"] == "high" for t in response.json())


@pytest.mark.asyncio
async def test_get_tasks_search_by_title():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        await client.post("/tasks/", json={
            "title": "Buy groceries", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        await client.post("/tasks/", json={
            "title": "Go to gym", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        response = await client.get("/tasks/?search=groceries", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Buy groceries"


@pytest.mark.asyncio
async def test_get_tasks_pagination():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        for i in range(5):
            await client.post("/tasks/", json={
                "title": f"Task {i}", "priority": "low", "status": "todo"
            }, headers={"Authorization": f"Bearer {token}"})
        response = await client.get("/tasks/?page=1&page_size=2", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_users_cannot_see_each_others_tasks():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token1 = await register_and_login(client, "user1@example.com", "user1")
        await client.post("/tasks/", json={
            "title": "User1 private task", "priority": "high", "status": "todo"
        }, headers={"Authorization": f"Bearer {token1}"})
        token2 = await register_and_login(client, "user2@example.com", "user2")
        response = await client.get("/tasks/", headers={
            "Authorization": f"Bearer {token2}"
        })
    assert response.status_code == 200
    assert len(response.json()) == 0


# Get Task by id test
@pytest.mark.asyncio
async def test_get_single_task_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        create = await client.post("/tasks/", json={
            "title": "Single task", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        task_id = create.json()["id"]
        response = await client.get(f"/tasks/{task_id}", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 200
    assert response.json()["id"] == task_id


@pytest.mark.asyncio
async def test_get_task_not_found():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        response = await client.get("/tasks/99999", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_another_users_task():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token1 = await register_and_login(client, "user1@example.com", "user1")
        create = await client.post("/tasks/", json={
            "title": "User1 task", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token1}"})
        task_id = create.json()["id"]
        token2 = await register_and_login(client, "user2@example.com", "user2")
        response = await client.get(f"/tasks/{task_id}", headers={
            "Authorization": f"Bearer {token2}"
        })
    assert response.status_code == 404


#Update Task tests
@pytest.mark.asyncio
async def test_update_task_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        create = await client.post("/tasks/", json={
            "title": "Old title", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        task_id = create.json()["id"]
        response = await client.put(f"/tasks/{task_id}", json={
            "title": "New title",
            "status": "in-progress"
        }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    assert response.json()["status"] == "in-progress"


@pytest.mark.asyncio
async def test_update_another_users_task():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token1 = await register_and_login(client, "user1@example.com", "user1")
        create = await client.post("/tasks/", json={
            "title": "User1 task", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token1}"})
        task_id = create.json()["id"]
        token2 = await register_and_login(client, "user2@example.com", "user2")
        response = await client.put(f"/tasks/{task_id}", json={
            "title": "Hacked title"
        }, headers={"Authorization": f"Bearer {token2}"})
    assert response.status_code == 404


# Delete task tests
@pytest.mark.asyncio
async def test_delete_task_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await register_and_login(client, "john@example.com", "john")
        create = await client.post("/tasks/", json={
            "title": "Task to delete", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token}"})
        task_id = create.json()["id"]
        response = await client.delete(f"/tasks/{task_id}", headers={
            "Authorization": f"Bearer {token}"
        })
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_task_owned_by_another_user():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token1 = await register_and_login(client, "user1@example.com", "user1")
        create = await client.post("/tasks/", json={
            "title": "User1 task", "priority": "low", "status": "todo"
        }, headers={"Authorization": f"Bearer {token1}"})
        task_id = create.json()["id"]
        token2 = await register_and_login(client, "user2@example.com", "user2")
        response = await client.delete(f"/tasks/{task_id}", headers={
            "Authorization": f"Bearer {token2}"
        })
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_task_without_token():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.delete("/tasks/1")
    assert response.status_code == 401