import axios from 'axios'

const request = axios.create({
  // 生产构建不依赖 .env 时也应使用 /api/v1，避免 build 后请求少 /v1
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 10000
})

request.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

function makeError(message, status, payload) {
  const error = new Error(message)
  error.status = status
  error.payload = payload
  return error
}

request.interceptors.response.use(
  response => {
    const data = response.data
    // 登录接口没有 code 包裹，原样返回
    if (data && data.access_token) return data
    // A 的后端统一响应：{ code: 0, message: 'ok', data: ... }
    if (data && data.code === 0) return data.data
    return Promise.reject(makeError(data && data.message ? data.message : '请求失败', response.status, data))
  },
  error => {
    const status = error.response && error.response.status
    const payload = error.response && error.response.data
    const detail = payload && payload.detail
    const message = detail || (payload && payload.message) || '网络异常，请稍后再试'

    if (status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('role')
      localStorage.removeItem('studentId')
      localStorage.removeItem('username')
    }

    return Promise.reject(makeError(message, status, payload))
  }
)

export default request
