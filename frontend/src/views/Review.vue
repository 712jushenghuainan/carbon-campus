<script setup>
// 审核工作台
// 优先调用 A 的 GET /api/v1/review/pending 获取真实待审列表；
// 由于 A 的后端暂时没有该接口，404 时自动降级为"手动输入打卡编号"模式，
// 审核通过仍调用真实接口 POST /api/v1/review/{id}/approve，保证流程闭环。
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { reviewApi } from '../api'

const loading = ref(true)
const list = ref([])
const useRealList = ref(false)   // true=真实列表接口可用；false=降级手动模式
const manualId = ref('')         // 手动输入的打卡编号
const approving = ref(false)

onMounted(async () => {
  try {
    const data = await reviewApi.pending()
    // 兼容 {code:0,data:[...]} 与直接数组两种返回
    list.value = Array.isArray(data) ? data : (data && data.list) || []
    useRealList.value = true
  } catch (err) {
    // 接口不存在（404）或暂无数据接口：降级为手动输入模式，不再展示点了必失败的假数据
    useRealList.value = false
    list.value = []
  } finally {
    loading.value = false
  }
})

// 执行审核通过：confrim 二次确认 -> 调真接口 -> 成功后更新本行状态
async function approve(id, row) {
  const numId = Number(id)
  if (!numId || numId <= 0) {
    ElMessage.warning('请输入有效的打卡编号（正整数）')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确认通过打卡编号 ${numId}？通过后将自动发放积分。`,
      '审核确认',
      { type: 'warning' }
    )
    approving.value = true
    const res = await reviewApi.approve(numId)
    const points = res && res.points_issued != null ? res.points_issued : (res && res.data && res.data.points_issued)
    ElMessage.success(`审核通过${points != null ? '，发放 ' + points + ' 积分' : ''}`)

    // 同步本地提交记录的状态（同一台电脑测试时，学生再打开打卡记录页能看到已通过）
    try {
      const records = JSON.parse(localStorage.getItem('cc_my_records') || '[]')
      const hit = records.find(x => String(x.id) === String(numId))
      if (hit) {
        hit.status = 'approved'
        localStorage.setItem('cc_my_records', JSON.stringify(records))
      }
    } catch (e) { /* 忽略本地存储异常 */ }

    if (row) row.status = 'approved'
    else manualId.value = ''   // 手动模式清空输入
  } catch (err) {
    if (err !== 'cancel' && err !== 'close') {
      // 后端 404 "记录不存在" 在这里显示，提示用户核对编号
      ElMessage.error(err.message || '审核失败，请检查打卡编号')
    }
  } finally {
    approving.value = false
  }
}

// 手动模式下点击"通过"
function handleManualApprove() {
  approve(manualId.value, null)
}
</script>

<template>
  <div>
    <h2>审核工作台</h2>
    <p class="sub">对待审核的打卡进行复核，通过后自动发放积分。</p>

    <el-skeleton v-if="loading" :rows="5" animated />

    <!-- 模式一：真实列表接口可用 -->
    <template v-else-if="useRealList">
      <el-empty v-if="!list.length" description="暂无待审核记录" />
      <el-table v-else :data="list" border stripe>
        <el-table-column prop="id" label="编号" width="90" />
        <el-table-column prop="studentId" label="学号" />
        <el-table-column prop="factorName" label="行为类型" />
        <el-table-column prop="amount" label="数量" width="90" />
        <el-table-column prop="reduction" label="减排量(kg)" width="110" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'approved' ? 'success' : 'warning'">
              {{ row.status === 'approved' ? '已通过' : '待审核' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'pending'"
              type="primary"
              size="small"
              :loading="approving"
              @click="approve(row.id, row)"
            >通过</el-button>
            <span v-else>—</span>
          </template>
        </el-table-column>
      </el-table>
    </template>

    <!-- 模式二：后端暂无列表接口，降级为手动输入编号（仍调真实审核接口） -->
    <template v-else>
      <el-alert
        type="info"
        show-icon
        class="mb"
        title="后端暂无待审列表接口，当前为手动审核模式"
        description="学生在打卡页提交后会看到「打卡编号」，让审核员输入该编号即可完成真实审核（数据来自数据库，不是假数据）。后端补上列表接口后，本页会自动切换为真实列表，无需改前端。"
      />

      <el-card header="按打卡编号审核" class="manual-card">
        <div class="manual-row">
          <el-input
            v-model="manualId"
            placeholder="输入学生提交后显示的打卡编号，如 1"
            size="large"
            clearable
            style="max-width: 360px"
            @keyup.enter="handleManualApprove"
          />
          <el-button
            type="primary"
            size="large"
            :loading="approving"
            @click="handleManualApprove"
          >审核通过</el-button>
        </div>
        <p class="flow-tip">完整流程：学生提交打卡 → 记下"打卡编号" → 审核员在此输入编号点通过 → 数据库状态变 approved 并发积分。</p>
      </el-card>
    </template>
  </div>
</template>

<style scoped>
.sub { color: #616161; margin: 8px 0 20px; }
.mb { margin-bottom: 16px; }
.manual-card { max-width: 760px; }
.manual-row { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.flow-tip { color: #616161; font-size: 12px; margin-top: 16px; line-height: 1.7; }
</style>
