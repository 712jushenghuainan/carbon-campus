from datetime import date
from decimal import Decimal

import pytest

from app.models.activity import Activity
from tests.helpers import add_factor, add_user, headers_for


def test_active_factors_are_public_and_only_enabled_factors_are_listed(client, db_session):
    add_factor(db_session, "步行", status=1)
    add_factor(db_session, "旧因子", status=0)
    response = client.get("/api/v1/factors")
    assert response.status_code == 200
    assert [row["name"] for row in response.json()["data"]] == ["步行"]


def test_activity_requires_authentication(client):
    response = client.post(
        "/api/v1/activities", json={"factor_id": 1, "amount": "1", "image_path": "proof.jpg"}
    )
    assert response.status_code == 401


def test_activity_submission_calculates_reduction_and_starts_pending(client, db_session):
    student = add_user(db_session)
    factor = add_factor(db_session)
    response = client.post(
        "/api/v1/activities",
        json={"factor_id": factor.id, "amount": "2", "image_path": "proof.jpg"},
        headers=headers_for(student),
    )
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["reduction"] == 0.342
    assert payload["status"] == "pending"
    record = db_session.query(Activity).one()
    assert record.biz_date == date.today()
    assert record.user_id == student.id


def test_duplicate_same_factor_same_day_is_rejected(client, db_session):
    student = add_user(db_session)
    factor = add_factor(db_session)
    payload = {"factor_id": factor.id, "amount": "1", "image_path": "proof.jpg"}
    assert client.post("/api/v1/activities", json=payload, headers=headers_for(student)).status_code == 200
    duplicate = client.post("/api/v1/activities", json=payload, headers=headers_for(student))
    assert duplicate.status_code == 400


@pytest.mark.parametrize("factor_id", [999, 0])
def test_missing_or_disabled_factor_is_rejected(client, db_session, factor_id):
    student = add_user(db_session)
    if factor_id == 0:
        factor = add_factor(db_session, status=0)
        factor_id = factor.id
    response = client.post(
        "/api/v1/activities",
        json={"factor_id": factor_id, "amount": "1", "image_path": "proof.jpg"},
        headers=headers_for(student),
    )
    assert response.status_code == 400


@pytest.mark.parametrize("amount", ["0", "-1", "not-a-number"])
def test_non_positive_or_invalid_amount_is_rejected(client, db_session, amount):
    student = add_user(db_session)
    factor = add_factor(db_session)
    response = client.post(
        "/api/v1/activities",
        json={"factor_id": factor.id, "amount": amount, "image_path": "proof.jpg"},
        headers=headers_for(student),
    )
    assert response.status_code == 422


def test_activity_requires_evidence_path(client, db_session):
    student = add_user(db_session)
    factor = add_factor(db_session)
    response = client.post(
        "/api/v1/activities", json={"factor_id": factor.id, "amount": 1}, headers=headers_for(student)
    )
    assert response.status_code == 422


def test_my_activities_only_returns_current_users_rows(client, db_session):
    student = add_user(db_session, student_id="stu00001")
    another = add_user(db_session, student_id="stu00002", username="另一个学生")
    factor = add_factor(db_session)
    for user in (student, another):
        client.post(
            "/api/v1/activities",
            json={"factor_id": factor.id, "amount": "1", "image_path": "proof.jpg"},
            headers=headers_for(user),
        )
    response = client.get("/api/v1/activities/my", headers=headers_for(student))
    assert response.status_code == 200
    assert len(response.json()["data"]) == 1
    assert response.json()["data"][0]["factorName"] == "步行"
    assert Decimal(str(response.json()["data"][0]["amount"])) == Decimal("1")


@pytest.mark.parametrize("query", ["limit=0", "limit=201", "offset=-1"])
def test_my_activities_rejects_invalid_pagination(client, db_session, query):
    student = add_user(db_session)
    response = client.get(f"/api/v1/activities/my?{query}", headers=headers_for(student))
    assert response.status_code == 422
