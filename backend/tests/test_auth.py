import pytest

from app.core.security import create_access_token
from app.models.user import User
from tests.helpers import add_user, headers_for


def test_register_success_and_default_student_role(client, db_session):
    response = client.post(
        "/api/v1/auth/register",
        json={"student_id": "stu12345", "username": "小林", "password": "secret123"},
    )
    assert response.status_code == 200
    assert response.json()["message"] == "注册成功"
    user = db_session.query(User).filter_by(student_id="stu12345").one()
    assert user.role == "student"
    assert user.password_hash != "secret123"


def test_register_ignores_client_role_and_cannot_escalate(client, db_session):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "student_id": "stu12346",
            "username": "小林",
            "password": "secret123",
            "role": "admin",
        },
    )
    assert response.status_code == 200
    assert db_session.query(User).filter_by(student_id="stu12346").one().role == "student"


def test_duplicate_student_id_is_rejected(client):
    payload = {"student_id": "stu12347", "username": "小林", "password": "secret123"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 200
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400
    assert "已被注册" in response.json()["detail"]


@pytest.mark.parametrize(
    "payload",
    [
        {"student_id": "12", "username": "甲", "password": "secret123"},
        {"student_id": "stu12348", "username": "甲", "password": "123"},
        {"student_id": "stu12349", "password": "secret123"},
    ],
)
def test_register_rejects_invalid_fields(client, payload):
    assert client.post("/api/v1/auth/register", json=payload).status_code == 422


def test_login_returns_bearer_token(client):
    client.post(
        "/api/v1/auth/register",
        json={"student_id": "stu12350", "username": "小林", "password": "secret123"},
    )
    response = client.post(
        "/api/v1/auth/login", json={"student_id": "stu12350", "password": "secret123"}
    )
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["role"] == "student"
    assert response.json()["access_token"]


@pytest.mark.parametrize("student_id,password", [("missing", "secret123"), ("stu00001", "wrong")])
def test_login_rejects_unknown_user_or_wrong_password(client, student_id, password):
    response = client.post(
        "/api/v1/auth/login", json={"student_id": student_id, "password": password}
    )
    assert response.status_code == 401


def test_protected_endpoint_rejects_missing_token(client):
    response = client.get("/api/v1/activities/my")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize("token", ["not-a-token", create_access_token({"role": "student"})])
def test_protected_endpoint_rejects_malformed_or_missing_subject(client, token):
    response = client.get("/api/v1/activities/my", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_protected_endpoint_rejects_token_for_nonexistent_user(client):
    token = create_access_token({"sub": "99999", "role": "student"})
    response = client.get("/api/v1/activities/my", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_role_dependency_denies_student_from_review_queue(client, db_session):
    student = add_user(db_session)
    response = client.get("/api/v1/review/pending", headers=headers_for(student))
    assert response.status_code == 403
