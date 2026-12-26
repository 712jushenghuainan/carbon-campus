<script setup>
// 注册页：对接 A 的 POST /api/v1/auth/register
// 字段与后端 UserRegister 一致：student_id(5-20) / username / password(6-20)
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { authApi } from '../api'

const router = useRouter()

const form = ref({ student_id: '', username: '', password: '', confirm: '' })
const loading = ref(false)
const errorMsg = ref('')

// 前端校验，和后端 schema 对齐，避免无谓请求
function validate() {
  const { student_id, username, password, confirm } = form.value
  if (!student_id || !username || !password || !confirm) return '请填写全部字段'
  if (student_id.length < 5 || student_id.length > 20) return '学号长度需为 5-20 位'
  if (password.length < 6 || password.length > 20) return '密码长度需为 6-20 位'
  if (password !== confirm) return '两次输入的密码不一致'
  return ''
}

async function handleRegister() {
  errorMsg.value = ''
  const msg = validate()
  if (msg) {
    errorMsg.value = msg
    return
  }
  loading.value = true
  try {
    await authApi.register({
      student_id: form.value.student_id,
      username: form.value.username,
      password: form.value.password
    })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (err) {
    errorMsg.value = err.message || '注册失败，请稍后重试'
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
        <h1>注册账号</h1>
        <p>碳迹校园 · 高校碳普惠行为激励平台</p>
      </div>

      <el-form @submit.prevent="handleRegister" label-position="top">
        <el-form-item label="学号">
          <el-input
            v-model="form.student_id"
            placeholder="请输入学号（5-20 位）"
            size="large"
            clearable
          />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input
            v-model="form.username"
            placeholder="请输入姓名"
            size="large"
            clearable
          />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码（6-20 位）"
            size="large"
            show-password
          />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input
            v-model="form.confirm"
            type="password"
            placeholder="请再次输入密码"
            size="large"
            show-password
            @keyup.enter="handleRegister"
          />
        </el-form-item>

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
          @click="handleRegister"
        >
          注册
        </el-button>
      </el-form>

      <p class="tip">
        已有账号？
        <router-link to="/login" class="link">返回登录</router-link>
      </p>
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
.tip { text-align: center; color: #9e9e9e; font-size: 13px; margin-top: 20px; }
.link { color: #1f5e46; font-weight: 500; }
</style>
