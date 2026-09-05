"""Tests for /auth: signup and login."""


def test_signup_success(client):
    response = client.post("/auth/signup", json={"email": "new@example.com", "password": "pass1234"})
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert "id" in data
    assert "hashed_password" not in data  # never leak the hash


def test_signup_duplicate_email_rejected(client):
    client.post("/auth/signup", json={"email": "dupe@example.com", "password": "pass1234"})
    response = client.post("/auth/signup", json={"email": "dupe@example.com", "password": "other pass"})
    assert response.status_code == 400


def test_login_success(client):
    client.post("/auth/signup", json={"email": "login@example.com", "password": "pass1234"})
    response = client.post(
        "/auth/login", data={"username": "login@example.com", "password": "pass1234"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password_rejected(client):
    client.post("/auth/signup", json={"email": "wrongpw@example.com", "password": "correctpass"})
    response = client.post(
        "/auth/login", data={"username": "wrongpw@example.com", "password": "wrongpass"}
    )
    assert response.status_code == 401


def test_login_nonexistent_user_rejected(client):
    response = client.post(
        "/auth/login", data={"username": "ghost@example.com", "password": "whatever"}
    )
    assert response.status_code == 401


def test_protected_route_requires_token(client):
    response = client.get("/applications/")
    assert response.status_code == 401
