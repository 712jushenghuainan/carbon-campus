<script setup>
// 登录页：对接 A 的 POST /api/v1/auth/login
// 收到的 role 决定跳哪个页面：student→首页，reviewer→审核台，admin→看板
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const form = ref({ student_id: '', password: '' })
const loading = ref(false)
const errorMsg = ref('') // 错误态：请求失败时显示

// 按角色跳转：三种角色的落地页不同
function redirectByRole(role) {
  if (role === 'reviewer') return '/review'
  if (role === 'admin') return '/dashboard'
  return '/home'
}

async function handleLogin() {
  errorMsg.value = ''
  if (!form.value.student_id || !form.value.password) {
    errorMsg.value = '请填写学号和密码'
    return
  }
  loading.value = true
  try {
    await userStore.login(form.value)
    ElMessage.success('登录成功')
    const target = route.query.redirect || redirectByRole(userStore.role)
    router.push(target)
  } catch (err) {
    // request.js 已经把错误统一处理成 Error 对象，取 message 显示
    errorMsg.value = err.message || '登录失败，请检查学号和密码'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="login-card">
      <div class="brand">
        <span class="brand-mark">C</span>
        <h1>碳迹校园</h1>
        <p>高校碳普惠行为激励平台</p>
      </div>

      <el-form @submit.prevent="handleLogin" label-position="top">
        <el-form-item label="学号">
          <el-input
            v-model="form.student_id"
            placeholder="请输入学号"
            size="large"
            clearable
          />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <!-- 错误态：登录失败时给出明确提示 -->
        <el-alert
          v-if="errorMsg"
          :title="errorMsg"
          type="error"
          show-icon
          class="error-alert"
        />

        <el-button
          type="primary"
          size="large"
          class="submit-btn"
          :loading="loading"
          @click="handleLogin"
        >
          登录
        </el-button>
      </el-form>

      <p class="tip">
        还没有账号？<router-link to="/register" class="link">立即注册</router-link>
      </p>
      <p class="tip">演示账号请向组长 A 获取（学生 / 审核员 / 管理员各一个）</p>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #1f5e46 0%, #2e8b6b 100%); padding: 20px;
}
.login-card {
  width: 100%; max-width: 420px; background: #fff; border-radius: 16px;
  padding: 40px 36px; box-shadow: 0 12px 40px rgba(0,0,0,0.12);
}
.brand { text-align: center; margin-bottom: 32px; }
.brand-mark {
  display: inline-flex; align-items: center; justify-content: center;
  width: 52px; height: 52px; border-radius: 14px;
  background: #1f5e46; color: #fff; font-size: 28px; font-weight: bold;
}
.brand h1 { margin: 12px 0 4px; color: #1f5e46; font-size: 24px; }
.brand p { margin: 0; color: #616161; font-size: 14px; }
.submit-btn { width: 100%; margin-top: 8px; }
.error-alert { margin-bottom: 12px; }
.tip { text-align: center; color: #9e9e9e; font-size: 12px; margin-top: 20px; }
.link { color: #1f5e46; font-weight: 500; }
</style>
