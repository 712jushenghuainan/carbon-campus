import uuid

from locust import HttpUser, between, task
from locust.exception import StopUser


class CarbonCampusUser(HttpUser):
    """One disposable student per simulated user; repeated reads model the dashboard flow."""

    wait_time = between(0.1, 0.5)

    def on_start(self):
        suffix = uuid.uuid4().hex[:14]
        self.student_id = f"L{suffix}"
        self.password = "LoadTest123!"
        registration = self.client.post(
            "/api/v1/auth/register",
            json={"student_id": self.student_id, "username": "压测学生", "password": self.password},
            name="POST /auth/register",
        )
        if registration.status_code != 200:
            raise StopUser()

        login = self.client.post(
            "/api/v1/auth/login",
            json={"student_id": self.student_id, "password": self.password},
            name="POST /auth/login",
        )
        if login.status_code != 200:
            raise StopUser()
        self.client.headers.update(
            {"Authorization": f"Bearer {login.json()['access_token']}"}
        )

        factors = self.client.get("/api/v1/factors", name="GET /factors")
        if factors.status_code == 200 and factors.json().get("data"):
            factor_id = factors.json()["data"][0]["id"]
            self.client.post(
                "/api/v1/activities",
                json={"factor_id": factor_id, "amount": "1", "image_path": "load-test.jpg"},
                name="POST /activities",
            )

    @task(4)
    def list_my_activities(self):
        self.client.get("/api/v1/activities/my", name="GET /activities/my")

    @task(3)
    def get_points_balance(self):
        self.client.get("/api/v1/points/balance", name="GET /points/balance")

    @task(2)
    def get_dashboard_trend(self):
        self.client.get("/api/v1/dashboard/trend?days=7", name="GET /dashboard/trend")

    @task(1)
    def list_tasks(self):
        self.client.get("/api/v1/tasks", name="GET /tasks")
