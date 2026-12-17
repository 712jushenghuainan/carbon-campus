# C-05 CI 运行证据

仓库 `712jushenghuainan/carbon-campus`，工作流 `quality`，提交 `35fd88e9b514ccfba4af95382ab9c6a94d78b7df`。

[成功运行 #4](https://github.com/712jushenghuainan/carbon-campus/actions/runs/49739969300)，触发事件 push，结论 success。此次证据于 2026-12-17 从 GitHub API 与原始 job 日志核验。

| Job | 结论 | 日志首尾时间（北京时间） | 日志时间跨度 |
|---|---|---|---|
| backend lint, test, scan, image | success | 2026-12-16 15:01:40 至 15:02:20 | 约40秒 |
| Playwright headless check-in flow | success | 2026-12-16 15:01:40 至 15:02:59 | 约80秒 |

耗时按完整 job 日志首尾时间计算，两个 job 并行执行。

后端日志记录 Python 3.11.18、83 passed、1 warning、pytest 3.58秒。覆盖率启用分支统计，综合值 93.92%，达到 60% 门禁。该值不能标为单独的分支覆盖率。本地 Python 3.14 环境综合值为 93.80%，两种环境分别记录，不混用数字。

浏览器日志为 1 passed，1.5秒。现有用例通过浏览器内 fetch 调用 API，不能作为 C-01 所需的三条真实 Vue 页面闭环证据。

原始证据位于 `reports/ci/backend.txt`、`reports/ci/browser.txt`、`reports/ci/jobs.json`。扫描、镜像构建与两项 job 步骤均成功。当前本地工作区新增修改尚未由本次 CI 覆盖。
