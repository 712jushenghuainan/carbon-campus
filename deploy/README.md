# 部署与运维手册

## 本地开发启动

1. 安装 Docker Desktop / Docker Compose v2。
2. 从仓库根目录复制 `.env.example` 为 `.env`，换掉所有密码和 `SECRET_KEY`。建议密码只用 URL 安全字符；不要把 `.env` 提交。
3. 运行 `docker compose up --build -d`，等待 MySQL、Redis、backend、frontend 都健康。
4. 打开 `http://localhost:8080/`、`http://localhost:8080/docs`、`http://localhost:8080/healthz`。
5. 如需演示角色账号，运行 `docker compose exec backend python -m app.sql.seed_demo`；账号学号固定，密码取自 `DEMO_*_PASSWORD` 环境项。只在本地演示库使用。

`frontend` 容器已接入成员 B 的 Vue 3 工程：Dockerfile 采用多阶段构建，先执行 `npm ci && npm run build` 生成 `frontend/dist`，再由 Nginx 托管并通过 `/api` 反向代理到 `backend:8000`，路由回退使用 `try_files $uri $uri/ /index.html`。`http://localhost:8080/` 可直接打开真实登录页并完成打卡流程；`/healthz` 用于容器健康检查。

## 监控

运行 `docker compose --profile observability up --build -d`。Prometheus：`http://localhost:9090`；Grafana：`http://localhost:3000`，初始用户名/密码取自 `.env` 的 `GRAFANA_USER` / `GRAFANA_PASSWORD`。Grafana 自动加载“碳迹校园运行概览”面板；Prometheus 加载 API 不可用、P95>500ms、5xx>1% 和任务处理失败四条告警规则。

指标：

- `http_requests_total`：按方法、路由模板和状态码统计请求/QPS。
- `http_request_duration_seconds`：请求延迟直方图。
- `task_processing_failures_total`：审核后更新任务进度失败次数。

通知投递地址尚未与小组的告警渠道绑定；在组内确定 webhook/邮件地址后，需要配置 Grafana Contact point 并完成一次触达演练。当前告警会在 Prometheus/Grafana 可见。

## 性能与安全

压测前启动本地服务并安装 `backend/requirements-load.txt`。从仓库根目录运行：

```powershell
py -3.11 -m pip install -r backend/requirements-load.txt
locust -f backend/load/locustfile.py --headless -u 200 -r 20 -t 10m --host http://127.0.0.1:8080 --csv reports/performance/carbon-campus
```

验收目标：P95 <500ms、总错误率 <1%。保存 Locust CSV，在 `backend/load/RESULTS_TEMPLATE.md` 回填环境和瓶颈分析。安全检查由 CI 跑 Bandit 与 pip-audit；高危漏洞为零，中低危逐条记录与处置。

## 部署与回滚

- 本地一键：`./deploy/scripts/deploy.ps1`（PowerShell）或 `./deploy/scripts/deploy.sh`（Linux/macOS）。
- 生产配置：先在目标机安全地创建 `.env.production`，再运行 `./deploy/scripts/deploy.ps1 -EnvFile .env.production -Production`。公网环境须将 HTTP_PORT 设为 80，或放在学校 HTTPS 入口 / 负载均衡器后；TLS 证书由该入口管理。
- 状态：`docker compose ps`；日志：`docker compose logs --tail 200 backend`；健康：`curl http://localhost:8080/healthz`。
- 更新：先备份，再拉取已审查的 release commit，运行部署脚本。回滚时 checkout 上一个已验收 tag 并重建镜像；数据库结构变更需另备回滚 SQL。

## 备份与恢复

备份：`./deploy/scripts/backup.ps1`，SQL 文件保存在 `deploy/backups/`（已加入 `.gitignore`）。恢复会覆盖目标库，必须明确确认：

```powershell
./deploy/scripts/restore.ps1 -BackupFile deploy/backups/<backup>.sql -ConfirmRestore
```

每次正式交付前在隔离库完成一次恢复演练，按 [恢复演练记录模板](restore-drill-template.md) 留存备份 SHA-256、耗时、表行数和登录/账本校验结果。

## 常见问题

| 症状 | 检查 |
|---|---|
| backend 一直 unhealthy | `docker compose logs mysql backend`；核对数据库用户口令、初始化脚本和端口 |
| 首次启动没有表 | MySQL 只在空数据卷首次初始化时执行脚本；确认挂载后，用新空卷重建前先备份需要保留的数据 |
| 8080 被占用 | 在 `.env` 修改 `HTTP_PORT` |
| API 401/403 | 检查 JWT 是否过期及账号角色；不要把 token 写入缺陷截图 |
| Grafana 无数据 | 用 `--profile observability` 启动，并检查 Prometheus target `backend:8000` 是否 UP |
| 恢复失败 | 先确认目标库与备份 SHA-256；在隔离库重试，不要覆盖唯一生产副本 |

## 缺陷日汇总

所有缺陷用 GitHub 的“缺陷报告”模板，至少写复现步骤、预期、实际、环境/commit、优先级。每日站会前查询未关闭 P0/P1，逐条报告负责人、阻塞和修复 PR；发布前 P0/P1 必须清零。当前 GitHub Project 看板需仓库管理员在 UI 中创建并设置 Backlog / To Do / In Progress / Review / Done 列。
