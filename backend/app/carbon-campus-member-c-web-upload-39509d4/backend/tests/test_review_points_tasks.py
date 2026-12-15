from datetime import date, timedelta

import pytest

from app.models.points_ledger import PointsLedger
from app.models.task import Task
from tests.helpers import (
    add_activity,
    add_factor,
    add_task,
    add_user,
    headers_for,
    join_task,
)


def test_pending_queue_requires_reviewer_role(client, db_session):
    student = add_user(db_session)
    response = client.get("/api/v1/review/pending", headers=headers_for(student))
    assert response.status_code == 403


def test_reviewer_can_list_pending_records(client, db_session):
    reviewer = add_user(db_session, role="reviewer", student_id="rev00001")
    student = add_user(db_session, student_id="stu00001")
    factor = add_factor(db_session)
    add_activity(db_session, student, factor)
    response = client.get("/api/v1/review/pending", headers=headers_for(reviewer))
    assert response.status_code == 200
    assert len(response.json()["data"]) == 1
    assert response.json()["data"][0]["studentId"] == student.student_id


def test_approve_missing_activity_returns_404(client, db_session):
    reviewer = add_user(db_session, role="reviewer", student_id="rev00001")
    response = client.post("/api/v1/review/999/approve", headers=headers_for(reviewer))
    assert response.status_code == 404


def test_approve_issues_points_and_changes_state_once(client, db_session):
    reviewer = add_user(db_session, role="reviewer", student_id="rev00001")
    student = add_user(db_session, student_id="stu00001")
    factor = add_factor(db_session)
    activity = add_activity(db_session, student, factor)
    first = client.post(f"/api/v1/review/{activity.id}/approve", headers=headers_for(reviewer))
    assert first.status_code == 200
    assert first.json()["data"]["points_issued"] == 17
    duplicate = client.post(f"/api/v1/review/{activity.id}/approve", headers=headers_for(reviewer))
    assert duplicate.status_code == 400
    assert db_session.query(PointsLedger).filter_by(user_id=student.id).count() == 1


def test_admin_can_approve_activity(client, db_session):
    admin = add_user(db_session, role="admin", student_id="adm00001")
    student = add_user(db_session, student_id="stu00001")
    factor = add_factor(db_session)
    activity = add_activity(db_session, student, factor)
    response = client.post(f"/api/v1/review/{activity.id}/approve", headers=headers_for(admin))
    assert response.status_code == 200


def test_points_balance_matches_ledger_and_approved_activity(client, db_session):
    student = add_user(db_session)
    factor = add_factor(db_session)
    add_activity(db_session, student, factor, status="approved")
    db_session.add_all(
        [
            PointsLedger(user_id=student.id, delta=20, reason="审核通过", ref_id=1),
            PointsLedger(user_id=student.id, delta=5, reason="任务奖励", ref_id=2),
        ]
    )
    db_session.commit()
    response = client.get("/api/v1/points/balance", headers=headers_for(student))
    data = response.json()["data"]
    assert response.status_code == 200
    assert data["points"] == 25
    assert data["totalReduction"] == 0.171
    assert data["approvedCount"] == 1


def test_balance_counts_pending_without_adding_reduction(client, db_session):
    student = add_user(db_session)
    factor = add_factor(db_session)
    add_activity(db_session, student, factor, status="pending")
    data = client.get("/api/v1/points/balance", headers=headers_for(student)).json()["data"]
    assert data["pendingCount"] == 1
    assert data["approvedCount"] == 0
    assert data["totalReduction"] == 0


def test_approval_advances_matching_joined_task_and_awards_task_points(client, db_session):
    reviewer = add_user(db_session, role="reviewer", student_id="rev00001")
    student = add_user(db_session, student_id="stu00001")
    factor = add_factor(db_session, name="步行")
    task = add_task(db_session, category="步行", target_count=1, points=30)
    join_task(db_session, task, student)
    activity = add_activity(db_session, student, factor)
    response = client.post(f"/api/v1/review/{activity.id}/approve", headers=headers_for(reviewer))
    assert response.status_code == 200
    progress = response.json()["data"]["task_progress"][0]
    assert progress["completed"] is True
    assert progress["pointsIssued"] == 30
    assert db_session.query(PointsLedger).filter_by(user_id=student.id).count() == 2


def test_task_progress_ignores_unjoined_participant(client, db_session):
    reviewer = add_user(db_session, role="reviewer", student_id="rev00001")
    student = add_user(db_session, student_id="stu00001")
    factor = add_factor(db_session)
    task = add_task(db_session)
    join_task(db_session, task, student, status="abandoned")
    activity = add_activity(db_session, student, factor)
    response = client.post(f"/api/v1/review/{activity.id}/approve", headers=headers_for(reviewer))
    assert response.json()["data"]["task_progress"] == []


def test_task_listing_requires_login_and_shows_current_participation(client, db_session):
    student = add_user(db_session)
    task = add_task(db_session)
    join_task(db_session, task, student, progress=1)
    assert client.get("/api/v1/tasks").status_code == 401
    response = client.get("/api/v1/tasks", headers=headers_for(student))
    assert response.status_code == 200
    assert response.json()["data"][0]["progress"] == 1


def test_student_can_join_task_once(client, db_session):
    student = add_user(db_session)
    task = add_task(db_session)
    headers = headers_for(student)
    assert client.post(f"/api/v1/tasks/{task.id}/join", headers=headers).status_code == 200
    duplicate = client.post(f"/api/v1/tasks/{task.id}/join", headers=headers)
    assert duplicate.status_code == 400


def test_reviewer_cannot_join_student_task(client, db_session):
    reviewer = add_user(db_session, role="reviewer", student_id="rev00001")
    task = add_task(db_session)
    assert client.post(f"/api/v1/tasks/{task.id}/join", headers=headers_for(reviewer)).status_code == 403


def test_join_missing_or_expired_task_returns_404(client, db_session):
    student = add_user(db_session)
    assert client.post("/api/v1/tasks/999/join", headers=headers_for(student)).status_code == 404
    old_task = Task(
        title="过期任务",
        category="低碳行动",
        points=10,
        target_count=1,
        start_date=date.today() - timedelta(days=4),
        end_date=date.today() - timedelta(days=1),
        status="active",
    )
    db_session.add(old_task)
    db_session.commit()
    assert client.post(f"/api/v1/tasks/{old_task.id}/join", headers=headers_for(student)).status_code == 404


def test_student_can_abandon_joined_task_but_not_completed_task(client, db_session):
    student = add_user(db_session)
    joined = add_task(db_session)
    completed = add_task(db_session, status="closed")
    join_task(db_session, joined, student)
    join_task(db_session, completed, student, status="completed")
    headers = headers_for(student)
    assert client.post(f"/api/v1/tasks/{joined.id}/abandon", headers=headers).status_code == 200
    assert client.post(f"/api/v1/tasks/{completed.id}/abandon", headers=headers).status_code == 400


def test_admin_task_creation_validates_factor_category_and_date_range(client, db_session):
    admin = add_user(db_session, role="admin", student_id="adm00001")
    headers = headers_for(admin)
    payload = {
        "title": "步行挑战",
        "category": "步行",
        "points": 20,
        "target_count": 3,
        "start_date": str(date.today()),
        "end_date": str(date.today() + timedelta(days=5)),
    }
    assert client.post("/api/v1/tasks", json=payload, headers=headers).status_code == 400
    add_factor(db_session, name="步行")
    assert client.post("/api/v1/tasks", json=payload, headers=headers).status_code == 200
    bad_dates = {**payload, "start_date": str(date.today() + timedelta(days=2)), "end_date": str(date.today())}
    assert client.post("/api/v1/tasks", json=bad_dates, headers=headers).status_code == 400


@pytest.mark.parametrize("field,value", [("points", 0), ("target_count", 0), ("title", "")])
def test_task_schema_rejects_invalid_limits(client, db_session, field, value):
    admin = add_user(db_session, role="admin", student_id="adm00001")
    payload = {
        "title": "低碳挑战",
        "category": "低碳行动",
        "points": 10,
        "target_count": 1,
        "start_date": str(date.today()),
        "end_date": str(date.today() + timedelta(days=2)),
    }
    payload[field] = value
    assert client.post("/api/v1/tasks", json=payload, headers=headers_for(admin)).status_code == 422
