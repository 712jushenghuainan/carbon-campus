<script setup>
// 打卡页：对接 A 的 GET /api/v1/factors 和 POST /api/v1/activities
// 因子下拉的单位（unit）随选择联动；提交后展示真实打卡编号和待审核状态。
// 已删除 localStorage 业务记录缓存：打卡记录页现在直接读数据库接口。
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { factorApi, activityApi } from '../api'

const loadingFactors = ref(true)
const factors = ref([])
const errorMsg = ref('')
const form = ref({ factor_id: '', amount: null, image_path: '' })
const submitting = ref(false)
const result = ref(null)

onMounted(async () => {
  try {
    factors.value = await factorApi.list()
  } catch (err) {
    errorMsg.value = err.message || '碳因子加载失败，请稍后重试'
  } finally {
    loadingFactors.value = false
  }
})

const currentUnit = () => {
  const f = factors.value.find(x => x.id === form.value.factor_id)
  return f ? f.unit : ''
}

const currentFactorValue = () => {
  const f = factors.value.find(x => x.id === form.value.factor_id)
  return f && f.ef != null ? f.ef : '—'
}

async function handleSubmit() {
  errorMsg.value = ''
  result.value = null
  if (!form.value.factor_id || !(Number(form.value.amount) > 0)) {
    errorMsg.value = '请选择行为类型并填写大于 0 的数量'
    return
  }
  submitting.value = true
  try {
    const res = await activityApi.submit({
      factor_id: Number(form.value.factor_id),
      amount: Number(form.value.amount),
      image_path: form.value.image_path || 'demo/evidence.jpg'
    })
    result.value = res
    ElMessage.success('打卡成功，等待审核')
    form.value.amount = null
  } catch (err) {
    errorMsg.value = err.message || '提交失败，请重试'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div>
    <h2>低碳打卡</h2>
    <p class="sub">选择行为类型，填写数据，提交后等待审核通过即可获得积分。</p>

    <el-alert v-if="errorMsg" :title="errorMsg" type="error" show-icon class="mb" />

    <el-skeleton v-if="loadingFactors" :rows="4" animated />

    <el-row v-else :gutter="20">
      <el-col :span="14">
        <el-card header="填写打卡信息">
          <el-form label-position="top">
            <el-form-item label="低碳行为类型">
              <el-select v-model="form.factor_id" placeholder="请选择行为类型" style="width:100%">
                <el-option
                  v-for="f in factors"
                  :key="f.id"
                  :label="f.name"
                  :value="f.id"
                />
              </el-select>
              <div v-if="currentUnit()" class="hint">单位：{{ currentUnit() }}，排放因子：{{ currentFactorValue() }}</div>
            </el-form-item>

            <el-form-item label="数量">
              <el-input-number v-model="form.amount" :min="0.01" :precision="2" style="width:100%" />
            </el-form-item>

            <el-form-item label="凭证图片路径（演示阶段可留空）">
              <el-input v-model="form.image_path" placeholder="如 demo/evidence.jpg" />
            </el-form-item>

            <el-button type="primary" :loading="submitting" @click="handleSubmit">
              提交打卡
            </el-button>
          </el-form>
        </el-card>
      </el-col>

      <el-col :span="10">
        <el-card header="提交结果">
          <el-empty v-if="!result" description="还没有提交记录" />
          <template v-else>
            <p>打卡编号：{{ result.activity_id }}</p>
            <p>预估减排量：{{ result.reduction }} kg</p>
            <p>当前状态：
              <el-tag type="warning">{{ result.status === 'pending' ? '待审核' : result.status }}</el-tag>
            </p>
          </template>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.sub { color: #616161; margin: 8px 0 20px; }
.mb { margin-bottom: 16px; }
.hint { color: #2e8b6b; font-size: 12px; margin-top: 4px; }
</style>
