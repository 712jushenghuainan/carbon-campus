// API 接口集中管理，字段名严格对齐成员A的后端代码
// 所有请求通过 request.js，它会自动带 token、处理统一响应和错误
import request from '../utils/request'

export const authApi = {
  // 注册：POST /api/v1/auth/register
  // 字段：student_id（学号）、username（姓名）、password（密码）
  register: (data) => request.post('/auth/register', data),

  // 登录：POST /api/v1/auth/login
  // 返回：{ access_token, token_type, role } —— 注意这个接口没有 code 包裹
  login: (data) => request.post('/auth/login', data)
}

export const factorApi = {
  // 碳因子列表：GET /api/v1/factors
  // 返回数组：[{ id, name, unit, ef }]
  list: () => request.get('/factors')
}

export const activityApi = {
  // 提交打卡：POST /api/v1/activities（已实现，字段对齐 A 的真实代码）
  submit: (data) => request.post('/activities', data),

  // 查询打卡列表：GET /api/v1/activities
  // 路径来自 A 的《03-详细设计说明书》表 5-1（打卡记录：本人/审核）
  // 文档已规划、代码尚未实现；调用 404 时前端降级为读本地提交记录
  myList: () => request.get('/activities')
}

export const reviewApi = {
  // 查询待审核列表：GET /api/v1/reviews/pending
  // 路径来自 A 的《03-详细设计说明书》表 5-1
  // 文档已规划、代码尚未实现；调用 404 时审核页降级为手动输入编号模式
  pending: () => request.get('/reviews/pending'),

  // 审核通过：POST /api/v1/review/{id}/approve
  // 注意：这里保持单数 review，与 A 当前已实现的代码一致（能跑通）；
  // 她文档写的是复数 /reviews/{id}/approve，等她按文档重构时前端需同步改这一行
  approve: (activityId) => request.post(`/review/${activityId}/approve`)
}
