// API 接口集中管理，路径与 A 在 develop 分支上最后确认的接口保持一致
// 所有请求通过 request.js，它会自动带 token、处理统一响应和错误
import request from '../utils/request'

export const authApi = {
  // 注册：POST /api/v1/auth/register
  register: (data) => request.post('/auth/register', data),

  // 登录：POST /api/v1/auth/login
  // 返回：{ access_token, token_type, role } —— 这个接口没有 code 包裹
  login: (data) => request.post('/auth/login', data)
}

export const factorApi = {
  // 碳因子列表：GET /api/v1/factors
  list: () => request.get('/factors')
}

export const activityApi = {
  // 提交打卡：POST /api/v1/activities
  submit: (data) => request.post('/activities', data),

  // 我的打卡记录：GET /api/v1/activities/my
  myList: (params = {}) => request.get('/activities/my', { params })
}

export const reviewApi = {
  // 待审核列表：GET /api/v1/review/pending
  pending: (params = {}) => request.get('/review/pending', { params }),

  // 审核通过：POST /api/v1/review/{id}/approve
  approve: (activityId) => request.post(`/review/${activityId}/approve`)
}

export const pointsApi = {
  // 我的积分余额与碳账户概览：GET /api/v1/points/balance
  balance: () => request.get('/points/balance')
}

export const leaderboardApi = {
  // 排行榜：GET /api/v1/leaderboards?type=&period=
  list: ({ type = 'personal', period = 'week', limit = 50 } = {}) =>
    request.get('/leaderboards', { params: { type, period, limit } })
}

export const dashboardApi = {
  // 看板汇总：GET /api/v1/dashboard/summary
  summary: () => request.get('/dashboard/summary'),

  // 减排与积分趋势：GET /api/v1/dashboard/trend
  trend: (days = 7) => request.get('/dashboard/trend', { params: { days } }),

  // 行为结构占比：GET /api/v1/dashboard/composition
  composition: (period = 'week') => request.get('/dashboard/composition', { params: { period } }),

  // 班级对比：GET /api/v1/dashboard/class-compare（当前返回空列表）
  classCompare: (period = 'week') => request.get('/dashboard/class-compare', { params: { period } })
}

export const taskApi = {
  // 进行中的任务列表：GET /api/v1/tasks
  list: () => request.get('/tasks'),

  // 我的任务：GET /api/v1/tasks/my
  my: () => request.get('/tasks/my'),

  // 报名任务：POST /api/v1/tasks/{id}/join
  join: (id) => request.post(`/tasks/${id}/join`),

  // 放弃任务：POST /api/v1/tasks/{id}/abandon
  abandon: (id) => request.post(`/tasks/${id}/abandon`),

  // 创建任务（管理员）：POST /api/v1/tasks
  create: (data) => request.post('/tasks', data)
}

export const aiApi = {
  // 生成低碳周报：POST /api/v1/ai/weekly-report
  weeklyReport: () => request.post('/ai/weekly-report'),

  // 低碳问答：POST /api/v1/ai/chat
  chat: (message) => request.post('/ai/chat', { message })
}
