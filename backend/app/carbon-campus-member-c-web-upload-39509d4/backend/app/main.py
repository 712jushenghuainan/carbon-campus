from time import perf_counter

from fastapi import Depends, FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.v1 import activities, ai, auth, dashboard, factors, leaderboards, points, review, tasks
from app.core.metrics import HTTP_REQUEST_DURATION, HTTP_REQUESTS
from app.models.base import get_db

app = FastAPI(title="碳迹校园 API", version="1.0.0")


@app.middleware("http")
async def observe_requests(request: Request, call_next):
    """Record low-cardinality request metrics for Prometheus."""
    started = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        if request.url.path != "/metrics":
            route = request.scope.get("route")
            route_name = getattr(route, "path", "unmatched")
            HTTP_REQUESTS.labels(request.method, route_name, "500").inc()
            HTTP_REQUEST_DURATION.labels(request.method, route_name).observe(
                perf_counter() - started
            )
        raise

    if request.url.path != "/metrics":
        route = request.scope.get("route")
        route_name = getattr(route, "path", "unmatched")
        HTTP_REQUESTS.labels(request.method, route_name, str(response.status_code)).inc()
        HTTP_REQUEST_DURATION.labels(request.method, route_name).observe(
            perf_counter() - started
        )
    return response

# 注册路由
app.include_router(auth.router, prefix="/api/v1")
app.include_router(factors.router, prefix="/api/v1")
app.include_router(activities.router, prefix="/api/v1")
app.include_router(review.router, prefix="/api/v1") # 确保这行加上了
app.include_router(points.router, prefix="/api/v1")
app.include_router(leaderboards.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"code": 0, "message": "ok", "data": "碳迹校园 API 服务已启动"}


@app.get("/healthz", include_in_schema=False)
def healthz(db: Session = Depends(get_db)):
    """Readiness check; returns 503 if the database is unavailable."""
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
