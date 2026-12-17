# Locust 实测结果

结论为未通过。该轮按200目标用户运行610秒，初始化失败造成用户数下降，不能认定满足200并发持续10分钟。

## 执行条件

代码基线 `35fd88e9b514ccfba4af95382ab9c6a94d78b7df`，工作区使用MySQL 8.0.45-debian。
工具 locust 2.48.0 from C:\Users\lenovo\Documents\Codex\2026-12-15\c\carbon-campus\.venv-load\Lib\site-packages\locust (Python 3.14.6)。负载发生器与被测服务共用同一台Windows主机，Docker容器使用Linux。
目标200用户，每秒增加20用户，运行610秒。原始命令和环境见 reports/performance/run-manifest.json。
历史CSV共603条汇总采样，实际用户数最大200、最后80。
Docker资源配额和完整容器资源指标未采集，瓶颈根因未确认。

## 原始统计

| 请求 | 请求数 | 失败数 | 失败率 | P50 ms | P95 ms | P99 ms | RPS |
|---|---:|---:|---:|---:|---:|---:|---:|
| GET /activities/my | 761 | 606 | 79.63% | 30000 | 30000 | 30000 | 1.25 |
| GET /dashboard/trend | 382 | 314 | 82.20% | 30000 | 30000 | 30000 | 0.63 |
| GET /factors | 80 | 0 | 0.00% | 68 | 220 | 317 | 0.13 |
| GET /points/balance | 544 | 452 | 83.09% | 30000 | 30000 | 30000 | 0.89 |
| GET /tasks | 197 | 150 | 76.14% | 30000 | 30000 | 30000 | 0.32 |
| POST /activities | 80 | 5 | 6.25% | 110 | 30000 | 30000 | 0.13 |
| POST /auth/login | 99 | 19 | 19.19% | 350 | 30000 | 30000 | 0.16 |
| POST /auth/register | 200 | 101 | 50.50% | 30000 | 30000 | 30000 | 0.33 |
| Aggregated | 2343 | 1647 | 70.29% | 30000 | 30000 | 30000 | 3.84 |

## 判定与分析

总请求2343，失败1647，失败率70.29%，P95为30000ms，RPS为3.84。
门槛为P95<500ms、失败率<1%，本轮未达到。实际用户数下降同样不满足并发持续时长要求。
失败主要为Nginx 504，约30秒与配置的proxy_read_timeout一致。Prometheus抓取backend指标超时，详见telemetry/targets-during-load.json。
仅凭此数据不能判定数据库、线程池或CPU中的哪一项是根因。后续需取得backend/MySQL容器日志和连接池、CPU数据，并修复初始化失败退出导致用户数下降的脚本行为，再分别执行预置账号稳态与注册突发场景。
现有脚本在注册、登录、查询因子、提交一次打卡后，按4:3:2:1查询记录、积分、看板与任务，用户间等待0.1至0.5秒。这不是纯读接口场景。
未为通过指标而修改业务代码或延长Nginx超时。新增Nginx健康指标路径修复在测试期间没有部署。

## 证据文件

reports/performance/carbon-campus_stats.csv、carbon-campus_stats_history.csv、carbon-campus_failures.csv、carbon-campus_exceptions.csv、locust.txt、carbon-campus.html、run-manifest.json、exit-code.txt。
单用户smoke仅用于冒烟，独立存档，不与正式统计混合。

本次使用的脚本已归档为reports/performance/locustfile-baseline.py，SHA-256记录在run-manifest.json。当前工作区脚本增加了初始化重试，以避免StopUser导致用户数下降；该候选场景尚未复测，不能替换或覆盖本轮失败结果。原始文件随docs/evidence/member-c-20261217.zip提交。
