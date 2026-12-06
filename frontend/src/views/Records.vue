<script setup>
// 打卡记录页：状态标签、状态筛选、空态/加载态
// 数据来源优先级：
//   1) A 的 GET /api/v1/activities/my（真实接口，A 补上后自动生效）
//   2) 后端无接口时，读本地 localStorage 中「打卡页真实提交成功」的记录
// 不再使用任何假数据，页面会明确标注当前数据来源。
import { ref, onMounted, computed } from 'vue'
import { activityApi } from '../api'

const loading = ref(true)
const records = ref([])
const statusFilter = ref('all')
const source = ref('') // 'server' = 数据库真实数据；'local' = 本地真实提交记录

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

onMounted(async () => {
  try {
    // 优先尝试真实接口
    const data = await activityApi.myList()
    const list = Array.isArray(data) ? data : (data && data.data) || []
    records.value = list.map(normalize)
    source.value = 'server'
  } catch (err) {
    // 接口不存在(404)时，降级读本地真实提交记录
    try {
      records.value = JSON.parse(localStorage.getItem('cc_my_records') || '[]').map(normalize)
    } catch (e) {
      records.value = []
    }
    source.value = 'local'
  } finally {
    loading.value = false
  }
})

// 兼容后端返回字段与本地字段的差异
function normalize(r) {
  return {
    id: r.id,
    factorName: r.factorName || r.factor_name || (r.factor && r.factor.name) || `因子#${r.factor_id || '—'}`,
    amount: r.amount,
    reduction: r.reduction,
    status: r.status,
    date: r.date || r.biz_date || (r.created_at && String(r.created_at).slice(0, 10)) || '—'
  }
}
</script>

<template>
  <div>
    <h2>打卡记录</h2>

    <el-alert
      v-if="source === 'local'"
      type="info"
      show-icon
      class="source-tip"
      title="当前显示你的真实提交记录（本地保存）"
      description="后端暂无「查询打卡记录」接口，这里显示你在打卡页成功提交的记录。等 A 补上 GET /activities/my 接口后，会自动切换为数据库实时数据。"
    />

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
    <el-table v-else :data="filtered" border stripe>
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
</template>

<style scoped>
.filter-bar { margin: 16px 0; }
.source-tip { margin-top: 12px; }
</style>
