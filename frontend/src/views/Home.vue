<script setup>
// 碳账户首页：积分、减排、等级、审核状态全部来自真实接口 GET /api/v1/points/balance
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { pointsApi } from '../api'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(true)
const errorMsg = ref('')
const account = ref(null)

async function loadAccount() {
  loading.value = true
  errorMsg.value = ''
  try {
    const data = await pointsApi.balance()
    account.value = {
      totalReduction: Number(data.totalReduction || 0),
      points: Number(data.points || 0),
      level: data.level || '低碳新人',
      badgeCount: Number(data.badgeCount || 0),
      approvedCount: Number(data.approvedCount || 0),
      pendingCount: Number(data.pendingCount || 0)
    }
  } catch (err) {
    errorMsg.value = err.message || '碳账户数据加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadAccount)
</script>

<template>
  <div>
    <h2>碳账户首页</h2>
    <p class="welcome">你好，{{ userStore.studentId || '同学' }}，继续记录你的低碳行动吧</p>

    <el-skeleton v-if="loading" :rows="4" animated />

    <el-alert v-else-if="errorMsg" :title="errorMsg" type="error" show-icon>
      <template #default>
        <el-button size="small" type="primary" @click="loadAccount">重试</el-button>
      </template>
    </el-alert>

    <template v-else>
      <el-row :gutter="20">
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

      <el-alert
        class="mt"
        type="info"
        :closable="false"
        show-icon
        :title="`已通过 ${account.approvedCount} 次，待审核 ${account.pendingCount} 次`"
        description="积分和减排量来自后端审核通过后的真实数据。"
      />

      <el-card class="quick-card" header="快捷操作">
        <el-button type="primary" @click="router.push('/checkin')">去打卡</el-button>
        <el-button @click="router.push('/records')">查看记录</el-button>
        <el-button @click="router.push('/ranking')">看排行榜</el-button>
        <el-button @click="router.push('/tasks')">任务中心</el-button>
        <el-button @click="router.push('/ai')">AI 助手</el-button>
      </el-card>
    </template>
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
.mt { margin-top: 20px; }
</style>
