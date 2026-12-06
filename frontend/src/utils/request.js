import axios from 'axios'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 10000
})

request.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

request.interceptors.response.use(
  response => {
    const data = response.data
    if (data && data.access_token) return data
    if (data && data.code === 0) return data.data
    return Promise.reject(new Error(data && data.message ? data.message : '请求失败'))
  },
  error => {
    const detail = error.response && error.response.data && error.response.data.detail
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token')
    }
    return Promise.reject(new Error(detail || '网络异常，请稍后再试'))
  }
)

export default request