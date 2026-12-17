# 全量回归记录

执行时间 2026-12-17T11:57:08.929651+08:00

提交 SHA `35fd88e9b514ccfba4af95382ab9c6a94d78b7df`，分支 `test/member-c-evidence`，基于本轮拉取的 develop。

环境 Windows-11-10.0.26200-SP0，Python 3.14.6，SQLite 内存数据库。

执行命令 `python -m pytest --cov=app --cov-branch --cov-report=json:../reports/regression/coverage.json --cov-report=term --junitxml=../reports/regression/pytest.xml -p no:cacheprovider`

| 项目 | 实测结果 |
|---|---|
| 用例数 | 83 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0 |
| 语句覆盖率 | 95.15% |
| 分支覆盖率 | 83.33% |
| 启用分支统计后的综合覆盖率 | 93.80% |

原始证据 `reports/regression/pytest.txt`、`pytest.xml`、`coverage.json`。

83 条后端用例全部通过。存在 1 条 Starlette/httpx 弃用警告，详见日志。尚未验证真实 Vue UI、Compose 部署、压测与恢复演练，不能据此认定整体验收通过。未接入缺陷台账，P0/P1 数量未核实。已在本轮拉取的 develop 上重新执行，83 条通过，耗时 2.64 秒。

## 连接池候选修复后的回归

执行时间 2026-12-17T15:55:41.405888+08:00。工作区新增连接池配置、认证事务释放修复和2条针对性用例。原83条基线保持独立存档，此轮为85条。

通过85，失败0，错误0，跳过0。语句覆盖率95.07%，分支覆盖率82.43%，综合93.61%。

命令与原回归一致，输出目录改为reports/regression-after-fix。pytest日志记录4.13秒，1条弃用警告。Ruff检查通过，Bandit未发现告警。修复后容器重建与200用户压测尚未执行，不据此关闭性能P1缺陷。
