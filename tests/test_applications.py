"""Tests for /applications: full CRUD, ownership isolation."""


def test_create_application(client, auth_headers):
    response = client.post(
        "/applications/",
        json={"company": "Google", "role": "SWE", "status": "applied"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["company"] == "Google"
    assert data["status"] == "applied"


def test_list_applications(client, auth_headers):
    client.post("/applications/", json={"company": "Google", "role": "SWE"}, headers=auth_headers)
    client.post("/applications/", json={"company": "Meta", "role": "SWE"}, headers=auth_headers)

    response = client.get("/applications/", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_filter_applications_by_status(client, auth_headers):
    client.post("/applications/", json={"company": "Google", "role": "SWE", "status": "applied"}, headers=auth_headers)
    client.post("/applications/", json={"company": "Meta", "role": "SWE", "status": "interview"}, headers=auth_headers)

    response = client.get("/applications/?status_filter=interview", headers=auth_headers)
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["company"] == "Meta"


def test_update_application_status(client, auth_headers):
    create_resp = client.post(
        "/applications/", json={"company": "Google", "role": "SWE", "status": "applied"}, headers=auth_headers
    )
    app_id = create_resp.json()["id"]

    update_resp = client.patch(
        f"/applications/{app_id}", json={"status": "interview"}, headers=auth_headers
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["status"] == "interview"


def test_delete_application(client, auth_headers):
    create_resp = client.post(
        "/applications/", json={"company": "Google", "role": "SWE"}, headers=auth_headers
    )
    app_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/applications/{app_id}", headers=auth_headers)
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/applications/{app_id}", headers=auth_headers)
    assert get_resp.status_code == 404


def test_get_nonexistent_application_returns_404(client, auth_headers):
    response = client.get("/applications/9999", headers=auth_headers)
    assert response.status_code == 404


def test_users_cannot_see_each_others_applications(client):
    """Critical security test: user A must never see user B's data."""
    client.post("/auth/signup", json={"email": "userA@example.com", "password": "pass1234"})
    login_a = client.post("/auth/login", data={"username": "userA@example.com", "password": "pass1234"})
    headers_a = {"Authorization": f"Bearer {login_a.json()['access_token']}"}

    client.post("/auth/signup", json={"email": "userB@example.com", "password": "pass1234"})
    login_b = client.post("/auth/login", data={"username": "userB@example.com", "password": "pass1234"})
    headers_b = {"Authorization": f"Bearer {login_b.json()['access_token']}"}

    create_resp = client.post(
        "/applications/", json={"company": "SecretCo", "role": "SWE"}, headers=headers_a
    )
    app_id = create_resp.json()["id"]

    # User B tries to fetch user A's application — must fail.
    response = client.get(f"/applications/{app_id}", headers=headers_b)
    assert response.status_code == 404

    # User B's own list must be empty.
    list_resp = client.get("/applications/", headers=headers_b)
    assert list_resp.json() == []
