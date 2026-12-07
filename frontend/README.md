# 碳迹校园 · 前端工程

成员 B（前端与可视化）负责的 Vue 3 前端。技术栈：Vue 3 + Vite + Element Plus + Pinia + Vue Router + ECharts + Axios。

## 环境要求

- Node.js 18+（推荐 20 LTS）
- npm 9+

## 本地启动

```bash
cd frontend
npm install
npm run dev
```

浏览器打开终端显示的地址（默认 http://localhost:5173）。

## 登录演示

- 登录页支持三种角色：student（学生）、reviewer（审核员）、admin（管理员），登录后按角色跳转不同页面。
- 演示账号向组长 A 获取（后端 seed 脚本生成）。
- 后端未启动时，页面只展示错误提示或空态，不使用假数据冒充真实结果；需要真实数据时先启动后端（见 backend 说明）。

## 接口联调

- 开发环境变量在 `.env.development`：`VITE_API_BASE_URL=/api/v1`
- Vite 已配置代理：`/api` 转发到 `http://127.0.0.1:8000`（后端默认端口）。
- 后端接口前缀为 `/api/v1`，与成员 A 的代码一致。
- 请求封装在 `src/utils/request.js`：自动携带 Bearer token、统一处理响应与错误。
- 接口定义在 `src/api/index.js`：注册、登录、碳因子列表、打卡提交、审核通过。

## 页面清单

| 页面 | 路径 | 说明 | 数据来源 |
|---|---|---|---|
| 登录 | /login | 学号密码登录，角色跳转 | POST /auth/login |
| 注册 | /register | 学号/姓名/密码注册，前端校验 | POST /auth/register |
| 碳账户首页 | /home | 减排、积分、等级、审核状态 | GET /points/balance |
| 低碳打卡 | /checkin | 因子下拉、单位联动、提交打卡 | GET /factors、POST /activities |
| 打卡记录 | /records | 状态筛选、日期、空态、错误态 | GET /activities/my |
| 审核工作台 | /review | 待审列表、审核通过、权限提示 | GET /review/pending、POST /review/{id}/approve |
| 排行榜 | /ranking | 个人/宿舍/班级榜，周/月切换 | GET /leaderboards |
| 数据看板 | /dashboard | 汇总卡、趋势、结构、班级对比 | GET /dashboard/summary、/trend、/composition、/class-compare |
| 任务中心 | /tasks | 任务列表、我的任务、报名/放弃、创建任务 | GET /tasks、GET /tasks/my、POST /tasks/{id}/join、/abandon、POST /tasks |
| AI 助手 | /ai | 周报、问答、规则建议标注、错误重试 | POST /ai/weekly-report、POST /ai/chat |

## 目录结构

```
frontend/
├── src/
│   ├── api/          # 接口定义
│   ├── router/       # 路由与守卫
│   ├── stores/       # Pinia 状态
│   ├── views/        # 页面
│   ├── layouts/      # 主布局
│   ├── utils/        # 请求封装
│   └── main.js       # 入口
├── .env.development  # 开发环境变量
└── vite.config.js    # 含接口代理
```

## 构建

```bash
npm run build
```

输出在 `dist/`，可交给 Nginx 部署。
