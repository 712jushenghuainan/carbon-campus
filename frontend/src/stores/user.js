// Pinia 用户状态：管理 token、角色、用户信息
// 角色的三种取值：student（学生）、reviewer（审核员）、admin（管理员）
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '../api'

export const useUserStore = defineStore('user', () => {
  // token 存在 localStorage，刷新页面不丢失
  const token = ref(localStorage.getItem('token') || '')
  const role = ref(localStorage.getItem('role') || '')
  const studentId = ref(localStorage.getItem('studentId') || '')
  const username = ref(localStorage.getItem('username') || '')

  const isLoggedIn = computed(() => !!token.value)

  // 登录：调用后端接口，保存返回的 token 和 role
  async function login(loginForm) {
    // authApi.login 返回的就是 { access_token, token_type, role }
    const res = await authApi.login(loginForm)
    token.value = res.access_token
    role.value = res.role
    studentId.value = loginForm.student_id
    localStorage.setItem('token', res.access_token)
    localStorage.setItem('role', res.role)
    localStorage.setItem('studentId', loginForm.student_id)
    return res
  }

  // 退出：清理所有登录信息（安全要求：token 必须清理干净）
  function logout() {
    token.value = ''
    role.value = ''
    studentId.value = ''
    username.value = ''
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    localStorage.removeItem('studentId')
    localStorage.removeItem('username')
  }

  return { token, role, studentId, username, isLoggedIn, login, logout }
})
