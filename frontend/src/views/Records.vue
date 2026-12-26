<script setup>
// 打卡记录页：真实接口 GET /api/v1/activities/my
// 已删除 localStorage 业务降级，只展示后端数据库记录。
import { ref, onMounted, computed } from 'vue'
import { activityApi } from '../api'

const loading = ref(true)
const errorMsg = ref('')
const records = ref([])
const statusFilter = ref('all')

const statusMap = {
  pending: { label: '待审核', type: 'warning' },
  approved: { label: '已通过', type: 'success' },
  rejected: { label: '已驳回', type: 'danger' }
}

const filtered = computed(() =>
  statusFilter.value === 'all'
    ? records.value
    : records.value.filter(r => r.status === statusFilter.value)
)

function normalize(r) {
  return {
    id: r.id,
    factorName: r.factorName || r.factor_name || (r.factor && r.factor.name) || `因子#${r.factorId || r.factor_id || '—'}`,
    amount: r.amount,
    reduction: r.reduction,
    status: r.status,
    date: r.date || r.biz_date || (r.createdAt && String(r.createdAt).slice(0, 10)) || '—'
  }
}

async function loadRecords() {
  loading.value = true
  errorMsg.value = ''
  try {
    const data = await activityApi.myList()
    records.value = (Array.isArray(data) ? data : []).map(normalize)
  } catch (err) {
    errorMsg.value = err.message || '打卡记录加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadRecords)
</script>

<template>
  <div>
    <h2>打卡记录</h2>
    <p class="sub">这里显示数据库中你自己的真实打卡记录。</p>

    <el-alert
      v-if="errorMsg"
      :title="errorMsg"
      type="error"
      show-icon
      class="mb"
    >
      <template #default>
        <el-button size="small" type="primary" @click="loadRecords">重试</el-button>
      </template>
    </el-alert>

    <div class="filter-bar">
      <el-select v-model="statusFilter" style="width:160px">
        <el-option label="全部状态" value="all" />
        <el-option label="待审核" value="pending" />
        <el-option label="已通过" value="approved" />
        <el-option label="已驳回" value="rejected" />
      </el-select>
    </div>

    <el-skeleton v-if="loading" :rows="5" animated />
    <el-empty v-else-if="!filtered.length" description="暂无打卡记录，先去打卡页提交一条吧" />
    <div v-else class="table-scroll">
    <el-table :data="filtered" border stripe>
      <el-table-column prop="id" label="编号" width="90" />
      <el-table-column prop="factorName" label="行为类型" />
      <el-table-column prop="amount" label="数量" width="100" />
      <el-table-column prop="reduction" label="减排量(kg)" width="120" />
      <el-table-column label="状态" width="110">
        <template #default="{ row }">
          <el-tag :type="statusMap[row.status]?.type || 'info'">
            {{ statusMap[row.status]?.label || row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="date" label="日期" width="120" />
    </el-table>
    </div>
  </div>
</template>

<style scoped>
.sub { color: #616161; margin: 8px 0 20px; }
.mb { margin-bottom: 16px; }
.filter-bar { margin: 16px 0; }
</style>
