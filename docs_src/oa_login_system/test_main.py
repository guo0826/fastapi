from fastapi.testclient import TestClient
from main import app, fake_users_db, pwd_context

client = TestClient(app)


def test_read_login_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "企业OA管理系统" in response.text


def test_login_success():
    response = client.post(
        "/api/login",
        json={
            "username": "admin@company.com",
            "password": "secret",
            "remember_me": False
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "expires_in" in data


def test_login_with_username():
    response = client.post(
        "/api/login",
        json={
            "username": "admin",
            "password": "secret",
            "remember_me": False
        }
    )
    assert response.status_code == 200


def test_login_wrong_password():
    response = client.post(
        "/api/login",
        json={
            "username": "admin@company.com",
            "password": "wrongpassword",
            "remember_me": False
        }
    )
    assert response.status_code == 401
    assert "Incorrect username or password" in response.json()["detail"]


def test_login_nonexistent_user():
    response = client.post(
        "/api/login",
        json={
            "username": "nonexistent@company.com",
            "password": "secret",
            "remember_me": False
        }
    )
    assert response.status_code == 401


def test_login_remember_me():
    response = client.post(
        "/api/login",
        json={
            "username": "admin@company.com",
            "password": "secret",
            "remember_me": True
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["expires_in"] == 30 * 24 * 60 * 60


def test_get_current_user():
    login_response = client.post(
        "/api/login",
        json={
            "username": "admin@company.com",
            "password": "secret",
            "remember_me": False
        }
    )
    token = login_response.json()["access_token"]
    
    response = client.get(
        "/api/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "admin"
    assert data["email"] == "admin@company.com"


def test_get_current_user_invalid_token():
    response = client.get(
        "/api/me",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == 401


def test_dashboard_with_valid_token():
    login_response = client.post(
        "/api/login",
        json={
            "username": "admin@company.com",
            "password": "secret",
            "remember_me": False
        }
    )
    token = login_response.json()["access_token"]
    
    response = client.get(
        "/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert "Welcome to Dashboard" in response.text


def test_dashboard_without_token():
    response = client.get("/dashboard")
    assert response.status_code == 401


def test_rate_limiting():
    for i in range(6):
        response = client.post(
            "/api/login",
            json={
                "username": "admin@company.com",
                "password": "wrongpassword",
                "remember_me": False
            }
        )
        if i < 5:
            assert response.status_code == 401
        else:
            assert response.status_code == 429
            assert "Too many login attempts" in response.json()["detail"]


def test_password_validation():
    response = client.post(
        "/api/login",
        json={
            "username": "admin@company.com",
            "password": "short",
            "remember_me": False
        }
    )
    assert response.status_code == 422


def test_username_validation():
    response = client.post(
        "/api/login",
        json={
            "username": "",
            "password": "secret",
            "remember_me": False
        }
    )
    assert response.status_code == 422
