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
  // 提交打卡：POST /api/v1/activities
  // 字段：factor_id（因子ID）、amount（数量>0）、image_path（凭证图片路径）
  submit: (data) => request.post('/activities', data),

  // 查询我的打卡记录：GET /api/v1/activities/my
  // 注意：A 的后端目前还没有这个接口，调用会 404；前端会降级为读本地提交记录
  // 等 A 补上接口后自动生效，无需改前端
  myList: () => request.get('/activities/my')
}

export const reviewApi = {
  // 查询待审核列表：GET /api/v1/review/pending
  // 注意：A 的后端目前还没有这个接口，调用会 404；前端会自动降级为手动输入编号模式
  // 等 A 补上接口后，这里无需改动，审核页会自动显示真实列表
  pending: () => request.get('/review/pending'),

  // 审核通过：POST /api/v1/review/{id}/approve
  approve: (activityId) => request.post(`/review/${activityId}/approve`)
}
