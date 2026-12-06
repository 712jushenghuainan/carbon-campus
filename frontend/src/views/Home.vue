<script setup>
// 碳账户首页：累计减排、积分、等级、快捷入口
// A 的碳账户接口尚未提供，先用 Mock 数据，字段口径与后端保持一致
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

// 三态：loading（加载中）、error（加载失败）、数据为空
const loading = ref(true)
const errorMsg = ref('')
// Mock 数据 —— 等 A 的碳账户接口就绪后，把这里换成接口返回值即可
const account = ref(null)

onMounted(async () => {
  // 模拟一次网络请求，演示加载态
  try {
    await new Promise(resolve => setTimeout(resolve, 400))
    // 目前后端没有碳账户接口，用假数据先把页面跑通
    account.value = {
      totalReduction: 12.6,  // 累计减排 kgCO2e
      points: 380,           // 当前积分
      level: '低碳达人',      // 等级
      badgeCount: 3          // 徽章数
    }
  } catch (err) {
    errorMsg.value = err.message || '数据加载失败'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div>
    <h2>碳账户首页</h2>
    <p class="welcome">你好，{{ userStore.studentId || '同学' }}，继续记录你的低碳行动吧</p>

    <!-- 加载态 -->
    <el-skeleton v-if="loading" :rows="4" animated />

    <!-- 错误态 -->
    <el-alert v-else-if="errorMsg" :title="errorMsg" type="error" show-icon />

    <!-- 空态 -->
    <el-empty v-else-if="!account" description="暂无碳账户数据" />

    <!-- 正常态：四张数据卡 -->
    <el-row v-else :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">累计减排</div>
          <div class="stat-value">{{ account.totalReduction }} <small>kg</small></div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">当前积分</div>
          <div class="stat-value">{{ account.points }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">碳等级</div>
          <div class="stat-value small-text">{{ account.level }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">已获徽章</div>
          <div class="stat-value">{{ account.badgeCount }} <small>枚</small></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷入口：打卡三步内完成 -->
    <el-card v-if="!loading && account" class="quick-card" header="快捷操作">
      <el-button type="primary" @click="router.push('/checkin')">去打卡</el-button>
      <el-button @click="router.push('/records')">查看记录</el-button>
      <el-button @click="router.push('/ranking')">看排行榜</el-button>
    </el-card>
  </div>
</template>

<style scoped>
.welcome { color: #616161; margin: 8px 0 24px; }
.stat-card { text-align: center; }
.stat-label { color: #616161; font-size: 14px; }
.stat-value { color: #1f5e46; font-size: 30px; font-weight: bold; margin-top: 8px; }
.stat-value small { font-size: 14px; }
.small-text { font-size: 22px; }
.quick-card { margin-top: 24px; }
</style>
