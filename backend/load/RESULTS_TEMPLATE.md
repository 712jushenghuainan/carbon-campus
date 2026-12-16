# 性能基线记录

## 执行条件

- Commit SHA：待执行
- 主机 / Docker 资源：待执行
- 测试时间：10 分钟
- 用户数 / 启动速率：200 / 20 每秒
- Locust 命令：`locust -f backend/load/locustfile.py --headless -u 200 -r 20 -t 10m --host http://127.0.0.1:8080 --csv reports/performance/carbon-campus`

## 结果（必须从原始 CSV 回填）

| 请求 | 数量 | 失败率 | P50 | P95 | P99 | RPS |
|---|---:|---:|---:|---:|---:|---:|
| 待执行 | — | — | — | — | — | — |

- 验收：总错误率 <1%，P95 <500ms。
- 原始文件：`reports/performance/` 下的 `*_stats.csv`、`*_stats_history.csv`、`*_failures.csv`。
- 瓶颈分析 / 修复建议：待有真实执行数据后填写；不预填结论。
