<script setup>
// 审核工作台：真实接口 GET /api/v1/review/pending + POST /api/v1/review/{id}/approve
// 已删除手动审核降级和 localStorage 状态同步，列表与状态完全来自后端。
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { reviewApi } from '../api'

const loading = ref(true)
const errorMsg = ref('')
const list = ref([])
const approvingId = ref(null)

async function loadPending() {
  loading.value = true
  errorMsg.value = ''
  try {
    const data = await reviewApi.pending()
    list.value = Array.isArray(data) ? data : []
  } catch (err) {
    if (err.status === 403) errorMsg.value = '无权限访问审核工作台，请使用审核员或管理员账号登录'
    else errorMsg.value = err.message || '待审列表加载失败'
  } finally {
    loading.value = false
  }
}

async function approve(row) {
  const id = Number(row.id)
  try {
    await ElMessageBox.confirm(
      `确认通过打卡编号 ${id}？通过后会自动发放积分。`,
      '审核确认',
      { type: 'warning' }
    )
    approvingId.value = id
    const res = await reviewApi.approve(id)
    const points = res && res.points_issued != null ? res.points_issued : null
    ElMessage.success(`审核通过${points != null ? `，发放 ${points} 积分` : ''}`)
    await loadPending()
  } catch (err) {
    if (err !== 'cancel' && err !== 'close') {
      ElMessage.error(err.message || '审核失败，请稍后再试')
    }
  } finally {
    approvingId.value = null
  }
}

onMounted(loadPending)
</script>

<template>
  <div>
    <h2>审核工作台</h2>
    <p class="sub">对待审核的打卡进行复核，通过后自动发放积分。</p>

    <el-alert
      v-if="errorMsg"
      :title="errorMsg"
      type="error"
      show-icon
      class="mb"
    >
      <template #default>
        <el-button size="small" type="primary" @click="loadPending">重试</el-button>
      </template>
    </el-alert>

    <el-skeleton v-if="loading" :rows="5" animated />
    <template v-else-if="!errorMsg">
      <el-empty v-if="!list.length" description="暂无待审核记录" />
      <div v-else class="table-scroll">
      <el-table :data="list" border stripe>
        <el-table-column prop="id" label="编号" width="90" />
        <el-table-column prop="studentId" label="学号" />
        <el-table-column prop="studentName" label="姓名" />
        <el-table-column prop="factorName" label="行为类型" />
        <el-table-column prop="amount" label="数量" width="90" />
        <el-table-column prop="reduction" label="减排量(kg)" width="110" />
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              size="small"
              :loading="approvingId === row.id"
              @click="approve(row)"
            >通过</el-button>
          </template>
        </el-table-column>
      </el-table>
      </div>
    </template>
  </div>
</template>

<style scoped>
.sub { color: #616161; margin: 8px 0 20px; }
.mb { margin-bottom: 16px; }
</style>
