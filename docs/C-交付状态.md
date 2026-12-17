# 成员C补充材料状态

本批为2026年12月17日的执行证据与候选修复，尚未完整验收。原始83条基线与修复后85条回归分开保存。

| 编号 | 当前状态 | 材料 |
|---|---|---|
| C-01 | 3条真实控件脚本已编写并通过收集检查，尚未执行Vue页面验收 | e2e/tests/real-ui-flow.spec.ts、e2e/REAL_UI_README.md |
| C-02 | 已执行610秒压测，性能未达标，未满足200用户持续10分钟 | backend/load/RESULTS.md、性能缺陷记录.md、原始证据包 |
| C-03 | 原83条及修复后85条分别通过；修复后综合覆盖率93.61% | backend/tests/REGRESSION.md、原始证据包 |
| C-04 | 原T01至T05的83条映射已补，新增2条修复回归单列 | backend/tests/TEST_PLAN.md附录A、B |
| C-05 | 既有develop提交的backend与browser两个job成功；本批修改尚无新CI结果 | C-05-CI运行证据.md、原始证据包 |
| C-06 | Bandit无告警，pip-audit未发现已知依赖漏洞，原始输出已保存 | 原始证据包内reports/security |
| C-07 | Compose已实际启动；Nginx探针修复尚待重建验证；恢复演练未执行 | deploy/scripts/start-c-evidence.ps1、原始证据包内reports/deployment |
| C-08 | 04/05已定点核对并标黄，保留原样式定义；姓名学号与逐页版式复核未完成 | 04/05 Word核对稿、C-08-核对记录.md |
| C-09 | 未录制 | deploy/demo-script.md仅为既有演示脚本 |

性能原始结果为2343次请求、1647次失败、错误率70.29%、P95为30000ms、平均3.84 RPS。用户最高200、最后80，不能声称性能达标。候选修复针对已观察到的QueuePool耗尽，提高可配置连接预算并在密码运算前释放查询事务，需重建和再次实测。

本批不合并B的前端分支，不把既有浏览器API流程当成真实Vue页面通过。核对稿缺少可用的bundled LibreOffice，尚未完成逐页渲染检查，不能当作已完成版式验收。
