"""Tests for the resume/JD matcher: both the pure logic and the API endpoint."""
from app.matcher import compute_match


def test_identical_texts_score_high():
    text = "Python developer with FastAPI and SQL experience"
    score, missing = compute_match(text, text)
    assert score > 90  # near-identical text should score very high
    assert missing == []


def test_completely_unrelated_texts_score_low():
    resume = "Professional chef specializing in French cuisine and pastry."
    jd = "Senior backend engineer needed with Kubernetes and Go experience."
    score, _ = compute_match(resume, jd)
    assert score < 20


def test_missing_keywords_excludes_generic_filler_words():
    resume = "Python developer with FastAPI experience."
    jd = "Looking for a strong, good candidate with excellent communication skills and FastAPI knowledge."
    _, missing = compute_match(resume, jd)
    # Generic filler words should never appear in the missing-keywords list.
    assert "good" not in missing
    assert "strong" not in missing
    assert "excellent" not in missing
    assert "knowledge" not in missing


def test_match_endpoint_with_text(client, auth_headers):
    response = client.post(
        "/match/",
        json={
            "resume_text": "Python developer with FastAPI and SQL experience",
            "job_description": "Need a Python developer with FastAPI and Docker skills",
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert "match_score" in data
    assert "docker" in data["missing_keywords"]


def test_match_score_attaches_to_application(client, auth_headers):
    create_resp = client.post(
        "/applications/", json={"company": "Google", "role": "SWE"}, headers=auth_headers
    )
    app_id = create_resp.json()["id"]

    client.post(
        "/match/",
        json={
            "resume_text": "Python developer",
            "job_description": "Python developer needed",
            "application_id": app_id,
        },
        headers=auth_headers,
    )

    get_resp = client.get(f"/applications/{app_id}", headers=auth_headers)
    assert get_resp.json()["match_score"] is not None
