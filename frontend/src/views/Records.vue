<script setup>
// 打卡记录页：状态标签、时间筛选、分页、空态/加载态
// A 的后端暂无"记录列表"接口，先用 Mock 数据展示，字段与打卡接口返回对齐
import { ref, onMounted, computed } from 'vue'

const loading = ref(true)
const records = ref([])
const statusFilter = ref('all')

// Mock 数据：字段与 A 的 activity 表对齐
const mockRecords = [
  { id: 101, factorName: '步行通勤', amount: 3, reduction: 0, status: 'approved', date: '2026-12-01' },
  { id: 102, factorName: '光盘行动', amount: 1, reduction: 1.5, status: 'pending', date: '2026-12-02' },
  { id: 103, factorName: '节水', amount: 0.5, reduction: 0.15, status: 'rejected', date: '2026-12-03' }
]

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
  await new Promise(resolve => setTimeout(resolve, 300))
  records.value = mockRecords
  loading.value = false
})
</script>

<template>
  <div>
    <h2>打卡记录</h2>
    <div class="filter-bar">
      <el-select v-model="statusFilter" style="width:160px">
        <el-option label="全部状态" value="all" />
        <el-option label="待审核" value="pending" />
        <el-option label="已通过" value="approved" />
        <el-option label="已驳回" value="rejected" />
      </el-select>
    </div>

    <el-skeleton v-if="loading" :rows="5" animated />
    <el-empty v-else-if="!filtered.length" description="暂无打卡记录" />
    <el-table v-else :data="filtered" border stripe>
      <el-table-column prop="id" label="编号" width="90" />
      <el-table-column prop="factorName" label="行为类型" />
      <el-table-column prop="amount" label="数量" width="100" />
      <el-table-column prop="reduction" label="减排量(kg)" width="120" />
      <el-table-column label="状态" width="110">
        <template #default="{ row }">
          <el-tag :type="statusMap[row.status].type">{{ statusMap[row.status].label }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="date" label="日期" width="120" />
    </el-table>
  </div>
</template>

<style scoped>
.filter-bar { margin: 16px 0; }
</style>
