async def test_register_and_login(client):
    res_reg = await client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "pass1234"}
    )
    assert res_reg.status_code in (200, 201)

    res_login = await client.post(
        "/auth/login",
        data= {"username": "test@example.com", "password": "pass1234"},
    )
    assert res_login.status_code == 200
    token_data = res_login.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"

async def test_create_and_get_tasks(client, auth_headers):
     res_create = await client.post(
         "/tasks/",
         json={"title": "Pytest study", "priority": 1},
         headers=auth_headers
     )
     assert res_create.status_code == 201
     assert res_create.json()["title"] == "Pytest study"

     res_list = await client.get("/tasks/", headers=auth_headers)
     assert res_list.status_code == 200
     assert len(res_list.json()) == 1

async def test_unauthorized_access(client):
    response = await client.get("/tasks/")
    assert response.status_code == 401

async def test_user_cannot_access_others_tasks(client, auth_headers):
    # 1. Первый пользователь создает задачу
    res_create = await client.post(
        "/tasks/",
        json={"title": "Секретная задача первого юзера"},
        headers=auth_headers
    )
    task_id = res_create.json()["id"]

    # 2. Регистрируем и логиним второго пользователя
    await client.post("/auth/register", json={"email": "hacker@example.com", "password": "password123"})
    login_res = await client.post("/auth/login", data={"username": "hacker@example.com", "password": "password123"})
    hacker_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # 3. Второй пользователь пытается получить или удалить задачу первого
    res_get = await client.get(f"/tasks/{task_id}", headers=hacker_headers)
    assert res_get.status_code == 404

    res_delete = await client.delete(f"/tasks/{task_id}", headers=hacker_headers)
    assert res_delete.status_code == 404

async def test_filter_and_pagination(client, auth_headers):
    # Создаем 3 задачи с разными статусами и приоритетами
    await client.post("/tasks/", json={"title": "Task 1", "is_done": False, "priority": 1}, headers=auth_headers)
    await client.post("/tasks/", json={"title": "Task 2", "is_done": True, "priority": 2}, headers=auth_headers)
    await client.post("/tasks/", json={"title": "Task 3", "is_done": True, "priority": 3}, headers=auth_headers)

    # Проверяем фильтр is_done=True
    res_done = await client.get("/tasks/?is_done=true", headers=auth_headers)
    assert res_done.status_code == 200
    assert len(res_done.json()) == 2

    # Проверяем пагинацию (limit=1, offset=1 -> должна вернуться вторая задача)
    res_page = await client.get("/tasks/?limit=1&offset=1", headers=auth_headers)
    assert res_page.status_code == 200
    assert len(res_page.json()) == 1
    assert res_page.json()[0]["title"] == "Task 2"
