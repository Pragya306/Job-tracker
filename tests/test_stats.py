"""Tests for /stats: dashboard summary and timeline."""


def test_stats_summary_empty(client, auth_headers):
    response = client.get("/stats/summary", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_applications"] == 0
    assert data["response_rate_percent"] == 0.0
    assert data["average_match_score"] is None


def test_stats_summary_with_data(client, auth_headers):
    for company, status in [("Google", "applied"), ("Meta", "interview"), ("Amazon", "offer"), ("Netflix", "rejected")]:
        client.post("/applications/", json={"company": company, "role": "SWE", "status": status}, headers=auth_headers)

    response = client.get("/stats/summary", headers=auth_headers)
    data = response.json()
    assert data["total_applications"] == 4
    assert data["status_breakdown"]["applied"] == 1
    assert data["status_breakdown"]["interview"] == 1
    # 3 of 4 applications moved past "applied" -> 75% response rate
    assert data["response_rate_percent"] == 75.0


def test_stats_timeline_structure(client, auth_headers):
    client.post("/applications/", json={"company": "Google", "role": "SWE"}, headers=auth_headers)

    response = client.get("/stats/timeline?weeks=4", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["weeks"]) == 4
    # Most recent week (last in the list) should reflect the application just created.
    assert data["weeks"][-1]["count"] == 1


def test_stats_scoped_to_user(client):
    """Stats must never leak another user's application counts."""
    client.post("/auth/signup", json={"email": "statsA@example.com", "password": "pass1234"})
    login_a = client.post("/auth/login", data={"username": "statsA@example.com", "password": "pass1234"})
    headers_a = {"Authorization": f"Bearer {login_a.json()['access_token']}"}
    client.post("/applications/", json={"company": "Google", "role": "SWE"}, headers=headers_a)

    client.post("/auth/signup", json={"email": "statsB@example.com", "password": "pass1234"})
    login_b = client.post("/auth/login", data={"username": "statsB@example.com", "password": "pass1234"})
    headers_b = {"Authorization": f"Bearer {login_b.json()['access_token']}"}

    response = client.get("/stats/summary", headers=headers_b)
    assert response.json()["total_applications"] == 0
