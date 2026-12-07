from fastapi import FastAPI
from app.api.v1 import auth, factors, activities, review, points, leaderboards, dashboard, tasks, ai

app = FastAPI(title="碳迹校园 API", version="1.0.0")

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