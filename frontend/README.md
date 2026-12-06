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
- 后端未启动时，页面使用 Mock 数据也能展示；需要真实数据时先启动后端（见 backend 说明）。

## 接口联调

- 开发环境变量在 `.env.development`：`VITE_API_BASE_URL=/api/v1`
- Vite 已配置代理：`/api` 转发到 `http://127.0.0.1:8000`（后端默认端口）。
- 后端接口前缀为 `/api/v1`，与成员 A 的代码一致。
- 请求封装在 `src/utils/request.js`：自动携带 Bearer token、统一处理响应与错误。
- 接口定义在 `src/api/index.js`：注册、登录、碳因子列表、打卡提交、审核通过。

## 页面清单

| 页面 | 路径 | 说明 | 数据来源 |
|---|---|---|---|
| 登录 | /login | 学号密码登录，角色跳转 | 真实接口 |
| 碳账户首页 | /home | 减排/积分/等级/徽章 | Mock（待 A 接口） |
| 低碳打卡 | /checkin | 因子联动、提交打卡 | 因子列表+提交为真实接口 |
| 打卡记录 | /records | 状态筛选、分页 | Mock（待 A 接口） |
| 审核工作台 | /review | 待审列表、审核通过 | 审核通过为真实接口 |
| 排行榜 | /ranking | 个人/宿舍/班级榜 | Mock（待 A 接口） |
| 数据看板 | /dashboard | 趋势/结构/对比三图 | Mock（待 A 接口） |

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
