from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import inspect

from app.api.v1 import auth
from app.core.deps import get_current_user
from app.core.security import create_access_token
from app.main import app
from app.models.base import get_db
from tests.helpers import add_user


def observe_request_sessions(monkeypatch):
    original_dependency = app.dependency_overrides[get_db]
    sessions = []

    def tracked_dependency():
        yield from capture_sessions(original_dependency(), sessions)

    monkeypatch.setitem(app.dependency_overrides, get_db, tracked_dependency)
    return sessions


def capture_sessions(dependency, sessions):
    for session in dependency:
        sessions.append(session)
        yield session


def test_register_releases_read_transaction_before_hashing(client, monkeypatch):
    sessions = observe_request_sessions(monkeypatch)
    original_hash = auth.get_password_hash
    observed = []

    def checked_hash(password):
        observed.append(sessions[-1].in_transaction())
        return original_hash(password)

    monkeypatch.setattr(auth, "get_password_hash", checked_hash)
    response = client.post(
        "/api/v1/auth/register",
        json={"student_id": "pool00001", "username": "连接测试", "password": "PoolTest123!"},
    )
    assert response.status_code == 200
    assert observed == [False]


def test_login_releases_read_transaction_before_password_check(client, monkeypatch):
    payload = {"student_id": "pool00002", "username": "连接测试", "password": "PoolTest123!"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 200
    sessions = observe_request_sessions(monkeypatch)
    original_verify = auth.verify_password
    observed = []

    def checked_verify(password, hashed):
        observed.append(sessions[-1].in_transaction())
        return original_verify(password, hashed)

    monkeypatch.setattr(auth, "verify_password", checked_verify)
    response = client.post(
        "/api/v1/auth/login",
        json={"student_id": payload["student_id"], "password": payload["password"]},
    )
    assert response.status_code == 200
    assert response.json()["access_token"]
    assert observed == [False]


def test_auth_dependency_releases_connection_before_handler(db_session):
    user = add_user(db_session)
    expected_id = user.id
    token = create_access_token({"sub": str(expected_id), "role": "student"})
    principal = get_current_user(
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=token),
        db_session,
    )
    assert not db_session.in_transaction()
    assert inspect(principal).detached
    assert principal.id == expected_id
    assert principal.role == "student"
    assert not db_session.in_transaction()
