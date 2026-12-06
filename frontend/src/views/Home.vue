<script setup>
// 碳账户首页：累计减排、积分、等级、快捷入口
// 优先读本机真实打卡记录（当前登录人 + 已审核通过），积分公式与后端一致。
// A 的碳账户接口就绪后，把 loadAccount 换成接口调用即可。
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

// 三态：loading（加载中）、error（加载失败）、数据为空
const loading = ref(true)
const errorMsg = ref('')
const account = ref(null)
const isDemo = ref(false)

// 等级阈值：按积分划分，口径与 A 确认后可调整
function levelOf(points) {
  if (points >= 1000) return '碳中和先锋'
  if (points >= 300) return '低碳达人'
  if (points >= 50) return '绿色新星'
  return '低碳新人'
}

function loadAccount() {
  let records = []
  try {
    records = JSON.parse(localStorage.getItem('cc_my_records') || '[]')
  } catch (e) { records = [] }

  // 只统计当前登录人、且已审核通过的打卡
  const mine = records.filter(r => r.status === 'approved' && r.studentId === userStore.studentId)
  if (!mine.length) {
    // 没有真实数据时显示空态，不再编造数字
    account.value = null
    return
  }

  const totalReduction = mine.reduce((sum, r) => sum + Number(r.reduction || 0), 0)
  const points = mine.reduce((sum, r) => sum + Math.max(0, Math.round(100 * Number(r.reduction || 0))), 0)
  account.value = {
    totalReduction: Number(totalReduction.toFixed(3)),
    points,
    level: levelOf(points),
    badgeCount: mine.length
  }
}

onMounted(async () => {
  try {
    await new Promise(resolve => setTimeout(resolve, 400))
    loadAccount()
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

    <!-- 空态：无已通过的打卡，不再显示假数字 -->
    <el-empty v-else-if="!account" description="暂无碳账户数据，去打卡并通过审核后这里会显示真实积分" />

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
