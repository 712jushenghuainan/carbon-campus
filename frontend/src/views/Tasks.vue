<script setup>
// 任务中心：对接 A 在 develop 分支新增的任务接口
// - 任务列表：GET /tasks
// - 我的任务：GET /tasks/my
// - 报名/放弃：POST /tasks/{id}/join、/tasks/{id}/abandon
// - 管理员创建任务：POST /tasks
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { taskApi, factorApi } from '../api'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const activeTab = ref('list')
const loading = ref(true)
const taskList = ref([])
const myList = ref([])
const errorMsg = ref('')
const actingId = ref(null)

function today() {
  return new Date().toISOString().slice(0, 10)
}

function afterDays(days) {
  const d = new Date()
  d.setDate(d.getDate() + days)
  return d.toISOString().slice(0, 10)
}

const createForm = reactive({
  title: '',
  description: '',
  category: '低碳行动',
  points: 10,
  target_count: 1,
  start_date: today(),
  end_date: afterDays(7)
})
const creating = ref(false)
// 创建任务的分类只允许「低碳行动」通用任务或已启用的碳因子名，与后端 create_task 校验一致
const categoryOptions = ref(['低碳行动'])

async function loadCategories() {
  try {
    const factors = await factorApi.list()
    const names = (Array.isArray(factors) ? factors : [])
      .map(item => item && item.name)
      .filter(Boolean)
    categoryOptions.value = Array.from(new Set(['低碳行动', ...names]))
  } catch {
    // 因子接口异常时至少保留通用任务分类，不影响任务列表展示
    categoryOptions.value = ['低碳行动']
  }
}

function normalize(row) {
  return {
    id: row.id,
    title: row.title || '未命名任务',
    description: row.description || '暂无说明',
    category: row.category || '低碳行动',
    points: Number(row.points || 0),
    targetCount: Number(row.targetCount || row.target_count || 0),
    startDate: row.startDate || row.start_date || '—',
    endDate: row.endDate || row.end_date || '—',
    status: row.status || 'active',
    joined: Boolean(row.joined),
    participationStatus: row.participationStatus || null,
    progress: Number(row.progress || 0),
    participantCount: Number(row.participantCount || 0),
    joinedAt: row.joinedAt || null
  }
}

function statusLabel(status) {
  const map = {
    joined: '进行中',
    completed: '已完成',
    abandoned: '已放弃'
  }
  return map[status] || '未报名'
}

function statusType(status) {
  const map = {
    joined: 'primary',
    completed: 'success',
    abandoned: 'info'
  }
  return map[status] || 'info'
}

async function loadAll() {
  loading.value = true
  errorMsg.value = ''
  try {
    const [all, mine] = await Promise.all([taskApi.list(), taskApi.my()])
    taskList.value = (Array.isArray(all) ? all : []).map(normalize)
    myList.value = (Array.isArray(mine) ? mine : []).map(normalize)
  } catch (err) {
    errorMsg.value = err.message || '任务数据加载失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

async function handleJoin(row) {
  if (userStore.role !== 'student') {
    ElMessage.warning('只有学生角色可以报名任务')
    return
  }
  actingId.value = row.id
  try {
    const res = await taskApi.join(row.id)
    ElMessage.success(res && res.message ? res.message : '报名成功')
    await loadAll()
  } catch (err) {
    if (err.status === 403) ElMessage.error('仅学生可报名任务')
    else ElMessage.error(err.message || '报名失败，请重试')
  } finally {
    actingId.value = null
  }
}

async function handleAbandon(row) {
  if (row.participationStatus === 'completed') {
    ElMessage.warning('已完成的任务不能放弃')
    return
  }
  if (userStore.role !== 'student') {
    ElMessage.warning('只有学生角色可以放弃任务')
    return
  }
  try {
    await ElMessageBox.confirm(`确认放弃任务「${row.title}」吗？`, '放弃任务', { type: 'warning' })
    actingId.value = row.id
    const res = await taskApi.abandon(row.id)
    ElMessage.success(res && res.message ? res.message : '已放弃任务')
    await loadAll()
  } catch (err) {
    if (err !== 'cancel' && err !== 'close') {
      ElMessage.error(err.message || '放弃失败，请重试')
    }
  } finally {
    actingId.value = null
  }
}

async function handleCreate() {
  if (!createForm.title.trim()) {
    ElMessage.warning('请填写任务标题')
    return
  }
  if (createForm.end_date < createForm.start_date) {
    ElMessage.warning('结束日期不能早于开始日期')
    return
  }
  creating.value = true
  try {
    const res = await taskApi.create({
      title: createForm.title.trim(),
      description: createForm.description.trim(),
      category: createForm.category.trim() || '低碳行动',
      points: Number(createForm.points),
      target_count: Number(createForm.target_count),
      start_date: createForm.start_date,
      end_date: createForm.end_date
    })
    ElMessage.success(res && res.message ? res.message : '任务创建成功')
    createForm.title = ''
    createForm.description = ''
    await loadAll()
  } catch (err) {
    if (err.status === 403) ElMessage.error('仅管理员可创建任务')
    else ElMessage.error(err.message || '创建任务失败，请重试')
  } finally {
    creating.value = false
  }
}

function actionLabel(row) {
  if (row.participationStatus === 'completed') return '已完成'
  if (row.joined) return '放弃'
  if (row.participationStatus === 'abandoned') return '再次报名'
  return '报名'
}

onMounted(() => {
  loadAll()
  loadCategories()
})
</script>

<template>
  <div>
    <h2>任务中心</h2>
    <p class="sub">报名低碳任务，跟进自己的参与进度；任务数据来自后端真实接口。</p>

    <el-alert
      v-if="errorMsg"
      :title="errorMsg"
      type="error"
      show-icon
      class="mb"
    >
      <template #default>
        <el-button size="small" type="primary" @click="loadAll">重试</el-button>
      </template>
    </el-alert>

    <el-card v-if="userStore.role === 'admin'" class="mb" header="创建任务（管理员）">
      <el-form :inline="true" label-position="top">
        <el-form-item label="任务标题">
          <el-input v-model="createForm.title" placeholder="如：宿舍节能周" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="createForm.category" style="width:140px" placeholder="选择分类">
            <el-option
              v-for="item in categoryOptions"
              :key="item"
              :label="item"
              :value="item"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="奖励积分">
          <el-input-number v-model="createForm.points" :min="1" :max="1000" />
        </el-form-item>
        <el-form-item label="目标次数">
          <el-input-number v-model="createForm.target_count" :min="1" :max="100" />
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="createForm.start_date" type="date" value-format="YYYY-MM-DD" placeholder="开始日期" />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker v-model="createForm.end_date" type="date" value-format="YYYY-MM-DD" placeholder="结束日期" />
        </el-form-item>
        <el-form-item label="任务说明">
          <el-input v-model="createForm.description" placeholder="选填" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="creating" @click="handleCreate">创建任务</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-tabs v-model="activeTab">
      <el-tab-pane label="全部任务" name="list" />
      <el-tab-pane label="我的任务" name="my" />
    </el-tabs>

    <el-skeleton v-if="loading" :rows="5" animated />

    <template v-else>
      <el-empty
        v-if="activeTab === 'list' && !taskList.length"
        description="暂无进行中的任务，管理员可在上方创建任务"
      />
      <el-empty
        v-else-if="activeTab === 'my' && !myList.length"
        description="你还没有报名任务，去全部任务里看看吧"
      />

      <div v-else class="table-scroll">
      <el-table :data="activeTab === 'list' ? taskList : myList" border stripe>
        <el-table-column prop="title" label="任务名称" min-width="160" />
        <el-table-column prop="category" label="分类" width="120" />
        <el-table-column prop="points" label="奖励积分" width="100" />
        <el-table-column label="进度" width="120">
          <template #default="{ row }">
            {{ row.progress }} / {{ row.targetCount }}
          </template>
        </el-table-column>
        <el-table-column prop="participantCount" label="参与人数" width="100" />
        <el-table-column prop="endDate" label="结束日期" width="120" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.participationStatus)">
              {{ statusLabel(row.participationStatus) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-tag v-if="row.participationStatus === 'completed'" type="success" size="small">
              已完成
            </el-tag>
            <el-button
              v-else-if="row.joined"
              size="small"
              type="warning"
              :loading="actingId === row.id"
              @click="handleAbandon(row)"
            >放弃</el-button>
            <el-button
              v-else
              size="small"
              type="primary"
              :loading="actingId === row.id"
              @click="handleJoin(row)"
            >{{ actionLabel(row) }}</el-button>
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
