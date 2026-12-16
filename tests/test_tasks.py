def test_register_and_login(client):
    res_reg = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "pass1234"}
    )
    assert res_reg.status_code in (200, 201)

    res_login = client.post(
        "/auth/login",
        data= {"username": "test@example.com", "password": "pass1234"},
    )
    assert res_login.status_code == 200
    token_data = res_login.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
def test_create_and_get_tasks(client):
     client.post("/auth/register", json={"email": "user1@example.com", "password": "123"})
     login = client.post("/auth/login", data={"username": "user1@example.com", "password": "123"})
     token = login.json()["access_token"]
     headers = {"Authorization": f"Bearer {token}"}

     res_create = client.post(
         "/tasks",
         json={"title": "Pytest study", "priority": 1},
         headers=headers
     )
     assert res_create.status_code in (200, 201)
     assert res_create.json()["title"] == "Pytest study"

     res_list = client.get("/tasks", headers=headers)
     assert res_list.status_code == 200
     assert len(res_list.json()) == 1

def test_unauthorized_access(client):
    response = client.get("/tasks")
    assert response.status_code == 401