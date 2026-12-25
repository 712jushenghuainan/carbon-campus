# 碳迹校园

高校碳普惠行为激励平台。当前仓库包含 FastAPI 后端、MySQL 初始化脚本、成员 C 的测试/CI/部署交付物，以及一个供联调使用的 Nginx 静态服务壳。正式 Vue 前端由成员 B 合并后接入 `deploy/frontend`。

## 本地启动

需要 Docker Desktop（含 Compose v2）和 Git。首次启动：

```powershell
Copy-Item .env.example .env
# 编辑 .env，将数据库密码、JWT Secret、Grafana 密码换成随机值
docker compose up --build -d
```

打开 `http://localhost:8080/`、API 文档 `http://localhost:8080/docs`。MySQL 首次启动自动执行 `backend/sql/init.sql`，脚本创建核心表并插入演示碳因子/任务。初始化完成后，可按需创建学生、审核员、管理员演示账号：

```powershell
docker compose exec backend python -m app.sql.seed_demo
```

示例密码只适用于本地演示。不要把 `.env` 或生产口令提交到 Git。

## 质量检查

```powershell
cd backend
py -3.11 -m pip install -r requirements-test.txt
ruff check app tests
pytest --cov=app --cov-branch --cov-report=term-missing
bandit -q -r app
pip-audit -r requirements.txt --strict
```

端到端浏览器用例在 `e2e/`，压测场景在 `backend/load/locustfile.py`。详细验收标准见 [测试计划](backend/tests/TEST_PLAN.md)。GitHub Actions 对 `main` / `develop` 的 push 和 PR 运行 lint、测试、扫描、镜像构建和 Playwright。要让失败检查真正阻止合并，仓库管理员还需在 GitHub Branch protection / Rulesets 中将 `backend lint, test, scan, image` 和 `Playwright headless check-in flow` 设为必需检查。

## 目录

- `backend/app/`：FastAPI 应用
- `backend/sql/init.sql`：MySQL 初始化结构与演示因子/任务
- `backend/tests/`：单测、接口回归、测试计划
- `e2e/`：Playwright headless 闭环
- `deploy/`：Nginx、Prometheus/Grafana、部署与备份恢复脚本
- `compose.yaml`：本地 MySQL / Redis / API / Nginx；监控通过 `observability` profile 启用
