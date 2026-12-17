# 真实 Vue 闭环

新增 real-ui-flow.spec.ts 共3条，数量分别1、2.5、0.25。每条创建独立学生，随后通过页面填写学号密码、点击登录、选择因子、填写数量与凭证路径、提交打卡、点击记录菜单、核对新记录并刷新验证持久化。API仅用于前置创建测试账号，不通过API替代页面业务操作。

选择器依据 B 的 feature/frontend-base 提交 2b5bb6543f065cde4e8593c00e3ba56d9ff37e69。当前 develop 的 Compose 前端仍为静态壳，此脚本尚未在真实 Vue Compose 环境执行，不记为通过。合入前端并将生产 API 基址设为 /api/v1 后运行。

在 PowerShell 的 e2e 目录执行以下命令。

```powershell
$env:E2E_BASE_URL = 'http://127.0.0.1:18080'
npx playwright test tests/real-ui-flow.spec.ts
```

报告在 reports/e2e，失败截图与 trace 在 e2e/test-results，成功记录页截图和控制台错误清单作为附件包含在HTML报告内。三个用例都要求控制台无error且无pageerror，失败不会自动跳过。原 activity-flow.spec.ts 仍作为浏览器API测试保留，不能替代这3条验收。
