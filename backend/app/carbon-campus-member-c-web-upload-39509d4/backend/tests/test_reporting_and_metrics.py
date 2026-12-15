
import pytest

from app.api.v1 import review as review_api
from app.models.points_ledger import PointsLedger
from tests.helpers import add_activity, add_factor, add_user, headers_for


def test_root_and_readiness_endpoints(client):
    assert client.get("/").json()["code"] == 0
    assert client.get("/healthz").json() == {"status": "ok"}


def test_metrics_endpoint_exports_request_series(client):
    client.get("/")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
    assert "http_request_duration_seconds_bucket" in response.text


def test_dashboard_summary_requires_token_and_reports_aggregates(client, db_session):
    student = add_user(db_session)
    factor = add_factor(db_session)
    add_activity(db_session, student, factor, status="approved")
    db_session.add(PointsLedger(user_id=student.id, delta=12, reason="测试积分"))
    db_session.commit()
    assert client.get("/api/v1/dashboard/summary").status_code == 401
    response = client.get("/api/v1/dashboard/summary", headers=headers_for(student))
    assert response.status_code == 200
    assert response.json()["data"]["totalReduction"] == 0.171
    assert response.json()["data"]["totalPoints"] == 12
    assert response.json()["data"]["studentCount"] == 1


def test_dashboard_trend_fills_days_without_activity_with_zero(client, db_session):
    student = add_user(db_session)
    response = client.get("/api/v1/dashboard/trend?days=3", headers=headers_for(student))
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data["dates"]) == 3
    assert data["reduction"] == [0, 0, 0]
    assert data["points"] == [0, 0, 0]


@pytest.mark.parametrize("days", [0, 31])
def test_dashboard_trend_rejects_days_outside_range(client, db_session, days):
    student = add_user(db_session)
    response = client.get(f"/api/v1/dashboard/trend?days={days}", headers=headers_for(student))
    assert response.status_code == 422


def test_dashboard_composition_is_approved_only_and_sums_percentages(client, db_session):
    student = add_user(db_session)
    walk = add_factor(db_session, name="步行")
    water = add_factor(db_session, name="节水", ef="0.1000")
    add_activity(db_session, student, walk, status="approved", reduction="0.200")
    add_activity(db_session, student, water, status="approved", amount="2", reduction="0.100")
    # A second factor is allowed on the same business date; pending rows must not appear.
    add_factor(db_session, name="待审因子")
    pending_factor = db_session.query(type(walk)).filter_by(name="待审因子").one()
    add_activity(db_session, student, pending_factor, status="pending")
    response = client.get("/api/v1/dashboard/composition", headers=headers_for(student))
    assert response.status_code == 200
    rows = response.json()["data"]
    assert {row["name"] for row in rows} == {"步行", "节水"}
    assert sum(row["percentage"] for row in rows) == pytest.approx(100.0)


def test_class_compare_is_admin_only_and_returns_documented_empty_state(client, db_session):
    student = add_user(db_session)
    admin = add_user(db_session, role="admin", student_id="adm00001")
    assert client.get("/api/v1/dashboard/class-compare", headers=headers_for(student)).status_code == 403
    response = client.get("/api/v1/dashboard/class-compare", headers=headers_for(admin))
    assert response.status_code == 200
    assert response.json()["data"] == []


def test_leaderboard_orders_personal_points_and_validates_filters(client, db_session):
    one = add_user(db_session, student_id="stu00001", username="甲")
    two = add_user(db_session, student_id="stu00002", username="乙")
    db_session.add_all(
        [
            PointsLedger(user_id=one.id, delta=10, reason="积分"),
            PointsLedger(user_id=two.id, delta=20, reason="积分"),
        ]
    )
    db_session.commit()
    response = client.get("/api/v1/leaderboards?type=personal&period=week", headers=headers_for(one))
    assert response.status_code == 200
    assert response.json()["data"][0]["name"] == "乙"
    assert client.get("/api/v1/leaderboards?type=unknown", headers=headers_for(one)).status_code == 422


def test_dorm_leaderboard_groups_students(client, db_session):
    one = add_user(db_session, student_id="stu00001", dorm_id=7)
    two = add_user(db_session, student_id="stu00002", username="乙", dorm_id=7)
    db_session.add_all(
        [PointsLedger(user_id=one.id, delta=10, reason="积分"), PointsLedger(user_id=two.id, delta=5, reason="积分")]
    )
    db_session.commit()
    response = client.get("/api/v1/leaderboards?type=dorm", headers=headers_for(one))
    assert response.status_code == 200
    assert response.json()["data"][0]["memberCount"] == 2
    assert response.json()["data"][0]["points"] == 15


def test_ai_weekly_report_falls_back_to_rule_based_degraded_response(client, db_session):
    student = add_user(db_session)
    response = client.post("/api/v1/ai/weekly-report", headers=headers_for(student))
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["degraded"] is True
    assert data["source"] == "rule"
    assert len(data["suggestions"]) == 3


@pytest.mark.parametrize(
    ("message", "expected"),
    [("怎么提高积分", "积分"), ("任务怎么报名", "任务"), ("你好", "规则模板")],
)
def test_ai_chat_uses_local_rule_templates(client, db_session, message, expected):
    student = add_user(db_session)
    response = client.post("/api/v1/ai/chat", json={"message": message}, headers=headers_for(student))
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["source"] == "rule"
    assert data["degraded"] is True
    assert expected in data["answer"]


def test_task_progress_failure_is_counted_and_rolls_back_review(monkeypatch, client, db_session):
    reviewer = add_user(db_session, role="reviewer", student_id="rev00001")
    student = add_user(db_session, student_id="stu00001")
    factor = add_factor(db_session)
    activity = add_activity(db_session, student, factor)

    def fail(_db, _activity):
        raise RuntimeError("simulated task progress failure")

    monkeypatch.setattr(review_api, "apply_activity_to_tasks", fail)
    response = client.post(f"/api/v1/review/{activity.id}/approve", headers=headers_for(reviewer))
    assert response.status_code == 500
    db_session.refresh(activity)
    assert activity.status == "pending"
    metrics = client.get("/metrics").text
    assert 'task_processing_failures_total{operation="activity_task_progress"} 1.0' in metrics


def test_dashboard_composition_period_validation(client, db_session):
    student = add_user(db_session)
    assert client.get("/api/v1/dashboard/composition?period=year", headers=headers_for(student)).status_code == 422
