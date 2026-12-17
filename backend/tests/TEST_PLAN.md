# 碳迹校园测试计划（成员 C）

## 目标与范围

验证认证、低碳因子、打卡、核算、审核、积分账本、任务进度、排行榜、数据看板和 AI 规则降级。自动化测试使用独立 SQLite 内存库，不读取本机 `.env` 或连接真实数据；Compose 集成测试使用一次性 MySQL/Redis 容器。

## 策略与环境

| 层级 | 工具 | 主要检查 |
|---|---|---|
| 单元 | pytest | Decimal 核算、积分换算、等级边界 |
| API/集成 | pytest + FastAPI TestClient + SQLite | 字段校验、鉴权、重复打卡、审核幂等、任务状态、账本汇总 |
| 浏览器 E2E | Playwright Chromium（headless） | 登录 → 因子查询 → 打卡 → 查看记录 |
| 性能 | Locust | 200 并发、10 分钟、P95 < 500 ms、错误率 < 1% |
| 安全 | Bandit + pip-audit + 权限回归用例 | 静态代码、依赖漏洞、未登录/越权访问 |
| 部署 | Docker Compose | 健康检查、初始化、Nginx 转发、备份与恢复 |

## 准入 / 准出标准

- PR 必须通过 Ruff、pytest、覆盖率门禁（`app` 分支覆盖率 ≥60%）、Bandit、依赖扫描和镜像构建。
- E2E 主流程通过；所有 P0/P1 缺陷关闭后才允许发布。
- 性能报告必须附 Locust 原始 CSV；安全报告必须附扫描输出。未执行的项目标记“待运行”，不得用估算值代替。
- 回归报告记录 commit SHA、环境、执行时间、通过/失败/阻塞数量、覆盖率与 P0/P1 清单。

## 核心用例与追踪

| 模块 | 用例 / 断言 | 自动化位置 |
|---|---|---|
| 核算 | 正常精度、三位小数、非正数边界、0.5 积分取整边界 | `test_carbon_calc.py` |
| 认证 | 注册成功、重复学号、字段缺失/越界、不能自提管理员角色、正确登录、错密/未知用户 | `test_auth.py` |
| 鉴权 | 缺 token、损坏 token、缺 sub、用户不存在、学生访问审核接口被拒 | `test_auth.py` |
| 因子/打卡 | 停用/不存在因子、amount≤0、缺凭证、重复提交、待审状态、只读本人记录、分页边界 | `test_activities.py` |
| 审核/积分 | 待审列表角色限制、通过后记账、重复审核不重复记分、余额等于流水和、待审不计减排 | `test_review_points_tasks.py` |
| 任务 | 分类匹配、通用分类、未报名不累计、报名幂等、完成奖励只发一次、放弃/完成状态、管理员创建校验 | `test_review_points_tasks.py` |
| 看板/榜单/AI | 权限、聚合、空态、排序、参数边界、规则模板降级标记 | `test_reporting_and_metrics.py` |
| 可观测性 | `/healthz` 数据库探针、`/metrics` 请求直方图、任务处理失败计数 | `test_reporting_and_metrics.py` |
| 浏览器闭环 | 随机用户登录、提交有效因子、`/activities/my` 返回刚提交记录 | `../e2e/tests/activity-flow.spec.ts` |

## 缺陷等级

- **P0**：数据丢失/积分重复发放/认证绕过/核心服务不可用，阻断发布并立即通知 A。
- **P1**：核心打卡、审核、积分主流程失败或严重越权，阻断发布。
- **P2**：非核心功能异常且有可接受绕过，登记并排入 Sprint。
- **P3**：文案、样式或轻微体验问题。

## 回归记录模板

| 日期 / SHA | 环境 | 用例数 | 通过 | 失败 | 阻塞 | 覆盖率 | P0/P1 | 证据 |
|---|---|---:|---:|---:|---:|---:|---|---|
| 待执行 | 待执行 | 待执行 | 待执行 | 待执行 | 待执行 | 待执行 | 待清零 | CI 链接 / 日志 |

## 附录 A 用例编号映射

编号沿用 docs/04 和 05。实际条数取本轮 pytest XML，参数化的每组输入分别计数。

| 编号 | 文件与测试函数 | 断言要点（原始断言） | 实际条数 |
|---|---|---|---:|
| T01 | `test_carbon_calc.py::test_reduction_uses_decimal_and_three_places` | `assert calculate_reduction(Decimal(amount), Decimal(factor)) == Decimal(expected)` | 6 |
| T01 | `test_carbon_calc.py::test_non_positive_amount_has_zero_reduction` | `assert calculate_reduction(Decimal(amount), Decimal("0.5")) == Decimal("0.000")` | 2 |
| T01 | `test_carbon_calc.py::test_points_are_non_negative_integer_hundredths` | `assert calculate_points(Decimal(reduction)) == expected` | 6 |
| T01 | `test_carbon_calc.py::test_level_thresholds` | `assert level_of(points) == expected` | 7 |
| T02 | `test_auth.py::test_register_success_and_default_student_role` | `assert response.status_code == 200`<br>`assert response.json()["message"] == "注册成功"`<br>`assert user.role == "student"`<br>`assert user.password_hash != "secret123"` | 1 |
| T02 | `test_auth.py::test_register_ignores_client_role_and_cannot_escalate` | `assert response.status_code == 200`<br>`assert db_session.query(User).filter_by(student_id="stu12346").one().role == "student"` | 1 |
| T02 | `test_auth.py::test_duplicate_student_id_is_rejected` | `assert client.post("/api/v1/auth/register", json=payload).status_code == 200`<br>`assert response.status_code == 400`<br>`assert "已被注册" in response.json()["detail"]` | 1 |
| T02 | `test_auth.py::test_register_rejects_invalid_fields` | `assert client.post("/api/v1/auth/register", json=payload).status_code == 422` | 3 |
| T02 | `test_auth.py::test_login_returns_bearer_token` | `assert response.status_code == 200`<br>`assert response.json()["token_type"] == "bearer"`<br>`assert response.json()["role"] == "student"`<br>`assert response.json()["access_token"]` | 1 |
| T02 | `test_auth.py::test_login_rejects_unknown_user_or_wrong_password` | `assert response.status_code == 401` | 2 |
| T02 | `test_auth.py::test_protected_endpoint_rejects_missing_token` | `assert response.status_code == 401`<br>`assert response.headers["www-authenticate"] == "Bearer"` | 1 |
| T02 | `test_auth.py::test_protected_endpoint_rejects_malformed_or_missing_subject` | `assert response.status_code == 401` | 2 |
| T02 | `test_auth.py::test_protected_endpoint_rejects_token_for_nonexistent_user` | `assert response.status_code == 401` | 1 |
| T02 | `test_auth.py::test_role_dependency_denies_student_from_review_queue` | `assert response.status_code == 403` | 1 |
| T03 | `test_activities.py::test_active_factors_are_public_and_only_enabled_factors_are_listed` | `assert response.status_code == 200`<br>`assert [row["name"] for row in response.json()["data"]] == ["步行"]` | 1 |
| T03 | `test_activities.py::test_activity_requires_authentication` | `assert response.status_code == 401` | 1 |
| T03 | `test_activities.py::test_activity_submission_calculates_reduction_and_starts_pending` | `assert response.status_code == 200`<br>`assert payload["reduction"] == 0.342`<br>`assert payload["status"] == "pending"`<br>`assert record.biz_date == date.today()`<br>`assert record.user_id == student.id` | 1 |
| T03 | `test_activities.py::test_duplicate_same_factor_same_day_is_rejected` | `assert client.post("/api/v1/activities", json=payload, headers=headers_for(student)).status_code == 200`<br>`assert duplicate.status_code == 400` | 1 |
| T03 | `test_activities.py::test_missing_or_disabled_factor_is_rejected` | `assert response.status_code == 400` | 2 |
| T03 | `test_activities.py::test_non_positive_or_invalid_amount_is_rejected` | `assert response.status_code == 422` | 3 |
| T03 | `test_activities.py::test_activity_requires_evidence_path` | `assert response.status_code == 422` | 1 |
| T03 | `test_activities.py::test_my_activities_only_returns_current_users_rows` | `assert response.status_code == 200`<br>`assert len(response.json()["data"]) == 1`<br>`assert response.json()["data"][0]["factorName"] == "步行"`<br>`assert Decimal(str(response.json()["data"][0]["amount"])) == Decimal("1")` | 1 |
| T03 | `test_activities.py::test_my_activities_rejects_invalid_pagination` | `assert response.status_code == 422` | 3 |
| T04 | `test_review_points_tasks.py::test_pending_queue_requires_reviewer_role` | `assert response.status_code == 403` | 1 |
| T04 | `test_review_points_tasks.py::test_reviewer_can_list_pending_records` | `assert response.status_code == 200`<br>`assert len(response.json()["data"]) == 1`<br>`assert response.json()["data"][0]["studentId"] == student.student_id` | 1 |
| T04 | `test_review_points_tasks.py::test_approve_missing_activity_returns_404` | `assert response.status_code == 404` | 1 |
| T04 | `test_review_points_tasks.py::test_approve_issues_points_and_changes_state_once` | `assert first.status_code == 200`<br>`assert first.json()["data"]["points_issued"] == 17`<br>`assert duplicate.status_code == 400`<br>`assert db_session.query(PointsLedger).filter_by(user_id=student.id).count() == 1` | 1 |
| T04 | `test_review_points_tasks.py::test_admin_can_approve_activity` | `assert response.status_code == 200` | 1 |
| T04 | `test_review_points_tasks.py::test_points_balance_matches_ledger_and_approved_activity` | `assert response.status_code == 200`<br>`assert data["points"] == 25`<br>`assert data["totalReduction"] == 0.171`<br>`assert data["approvedCount"] == 1` | 1 |
| T04 | `test_review_points_tasks.py::test_balance_counts_pending_without_adding_reduction` | `assert data["pendingCount"] == 1`<br>`assert data["approvedCount"] == 0`<br>`assert data["totalReduction"] == 0` | 1 |
| T04 | `test_review_points_tasks.py::test_approval_advances_matching_joined_task_and_awards_task_points` | `assert response.status_code == 200`<br>`assert progress["completed"] is True`<br>`assert progress["pointsIssued"] == 30`<br>`assert db_session.query(PointsLedger).filter_by(user_id=student.id).count() == 2` | 1 |
| T04 | `test_review_points_tasks.py::test_task_progress_ignores_unjoined_participant` | `assert response.json()["data"]["task_progress"] == []` | 1 |
| T04 | `test_review_points_tasks.py::test_task_listing_requires_login_and_shows_current_participation` | `assert client.get("/api/v1/tasks").status_code == 401`<br>`assert response.status_code == 200`<br>`assert response.json()["data"][0]["progress"] == 1` | 1 |
| T04 | `test_review_points_tasks.py::test_student_can_join_task_once` | `assert client.post(f"/api/v1/tasks/{task.id}/join", headers=headers).status_code == 200`<br>`assert duplicate.status_code == 400` | 1 |
| T04 | `test_review_points_tasks.py::test_reviewer_cannot_join_student_task` | `assert client.post(f"/api/v1/tasks/{task.id}/join", headers=headers_for(reviewer)).status_code == 403` | 1 |
| T04 | `test_review_points_tasks.py::test_join_missing_or_expired_task_returns_404` | `assert client.post("/api/v1/tasks/999/join", headers=headers_for(student)).status_code == 404`<br>`assert client.post(f"/api/v1/tasks/{old_task.id}/join", headers=headers_for(student)).status_code == 404` | 1 |
| T04 | `test_review_points_tasks.py::test_student_can_abandon_joined_task_but_not_completed_task` | `assert client.post(f"/api/v1/tasks/{joined.id}/abandon", headers=headers).status_code == 200`<br>`assert client.post(f"/api/v1/tasks/{completed.id}/abandon", headers=headers).status_code == 400` | 1 |
| T04 | `test_review_points_tasks.py::test_admin_task_creation_validates_factor_category_and_date_range` | `assert client.post("/api/v1/tasks", json=payload, headers=headers).status_code == 400`<br>`assert client.post("/api/v1/tasks", json=payload, headers=headers).status_code == 200`<br>`assert client.post("/api/v1/tasks", json=bad_dates, headers=headers).status_code == 400` | 1 |
| T04 | `test_review_points_tasks.py::test_task_schema_rejects_invalid_limits` | `assert client.post("/api/v1/tasks", json=payload, headers=headers_for(admin)).status_code == 422` | 3 |
| T05 | `test_reporting_and_metrics.py::test_root_and_readiness_endpoints` | `assert client.get("/").json()["code"] == 0`<br>`assert client.get("/healthz").json() == {"status": "ok"}` | 1 |
| T05 | `test_reporting_and_metrics.py::test_metrics_endpoint_exports_request_series` | `assert response.status_code == 200`<br>`assert "http_requests_total" in response.text`<br>`assert "http_request_duration_seconds_bucket" in response.text` | 1 |
| T05 | `test_reporting_and_metrics.py::test_dashboard_summary_requires_token_and_reports_aggregates` | `assert client.get("/api/v1/dashboard/summary").status_code == 401`<br>`assert response.status_code == 200`<br>`assert response.json()["data"]["totalReduction"] == 0.171`<br>`assert response.json()["data"]["totalPoints"] == 12`<br>`assert response.json()["data"]["studentCount"] == 1` | 1 |
| T05 | `test_reporting_and_metrics.py::test_dashboard_trend_fills_days_without_activity_with_zero` | `assert response.status_code == 200`<br>`assert len(data["dates"]) == 3`<br>`assert data["reduction"] == [0, 0, 0]`<br>`assert data["points"] == [0, 0, 0]` | 1 |
| T05 | `test_reporting_and_metrics.py::test_dashboard_trend_rejects_days_outside_range` | `assert response.status_code == 422` | 2 |
| T05 | `test_reporting_and_metrics.py::test_dashboard_composition_is_approved_only_and_sums_percentages` | `assert response.status_code == 200`<br>`assert {row["name"] for row in rows} == {"步行", "节水"}`<br>`assert sum(row["percentage"] for row in rows) == pytest.approx(100.0)` | 1 |
| T05 | `test_reporting_and_metrics.py::test_class_compare_is_admin_only_and_returns_documented_empty_state` | `assert client.get("/api/v1/dashboard/class-compare", headers=headers_for(student)).status_code == 403`<br>`assert response.status_code == 200`<br>`assert response.json()["data"] == []` | 1 |
| T05 | `test_reporting_and_metrics.py::test_leaderboard_orders_personal_points_and_validates_filters` | `assert response.status_code == 200`<br>`assert response.json()["data"][0]["name"] == "乙"`<br>`assert client.get("/api/v1/leaderboards?type=unknown", headers=headers_for(one)).status_code == 422` | 1 |
| T05 | `test_reporting_and_metrics.py::test_dorm_leaderboard_groups_students` | `assert response.status_code == 200`<br>`assert response.json()["data"][0]["memberCount"] == 2`<br>`assert response.json()["data"][0]["points"] == 15` | 1 |
| T05 | `test_reporting_and_metrics.py::test_ai_weekly_report_falls_back_to_rule_based_degraded_response` | `assert response.status_code == 200`<br>`assert data["degraded"] is True`<br>`assert data["source"] == "rule"`<br>`assert len(data["suggestions"]) == 3` | 1 |
| T05 | `test_reporting_and_metrics.py::test_ai_chat_uses_local_rule_templates` | `assert response.status_code == 200`<br>`assert data["source"] == "rule"`<br>`assert data["degraded"] is True`<br>`assert expected in data["answer"]` | 3 |
| T05 | `test_reporting_and_metrics.py::test_task_progress_failure_is_counted_and_rolls_back_review` | `assert response.status_code == 500`<br>`assert activity.status == "pending"`<br>`assert 'task_processing_failures_total{operation="activity_task_progress"} 1.0' in metrics` | 1 |
| T05 | `test_reporting_and_metrics.py::test_dashboard_composition_period_validation` | `assert client.get("/api/v1/dashboard/composition?period=year", headers=headers_for(student)).status_code == 422` | 1 |

T01 为 21 条、T02 为 14 条、T03 为 14 条、T04 为 18 条、T05 为 16 条，合计 83 条。

T06 对应 `e2e/tests/activity-flow.spec.ts`，现有 1 条 API 浏览器流程，真实 UI 三条闭环待补，不计入 83 条。T07 对应 `backend/load/locustfile.py`、Bandit、pip-audit 和 deploy 脚本，均不计入 pytest 83 条。真实压测、扫描和演练结果须分别引用原始证据。

## 附录 B 并发缺陷修复新增回归

保留附录 A 原始83条基线。定位数据库连接池耗尽后新增以下2条，修复后全量为85条，不能将新总数继续写成83。

| 编号 | 文件与函数 | 断言 |
|---|---|---|
| T02-R1 | `test_connection_release.py::test_register_releases_read_transaction_before_hashing` | 注册哈希计算期间请求会话无活动事务，注册仍成功 |
| T02-R2 | `test_connection_release.py::test_login_releases_read_transaction_before_password_check` | 登录密码验证期间请求会话无活动事务，仍返回访问令牌 |

C-01已新增`e2e/tests/real-ui-flow.spec.ts`三条真实控件闭环，目前仅验证收集成功，尚未在Vue Compose环境执行。原有浏览器API测试单独保留。
