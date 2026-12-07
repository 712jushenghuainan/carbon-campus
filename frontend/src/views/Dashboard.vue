<script setup>
// 数据看板：真实接口
// - GET /dashboard/summary
// - GET /dashboard/trend
// - GET /dashboard/composition
// - GET /dashboard/class-compare（当前后端明确返回空列表）
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { dashboardApi } from '../api'

const loading = ref(true)
const errorMsg = ref('')
const summary = ref(null)

const trendRef = ref(null)
const structureRef = ref(null)
const compareRef = ref(null)
let charts = []

function initChart(el, option) {
  if (!el) return null
  const chart = echarts.init(el)
  chart.setOption(option)
  charts.push(chart)
  return chart
}

async function loadDashboard() {
  loading.value = true
  errorMsg.value = ''
  charts.forEach(c => c.dispose())
  charts = []
  try {
    const [summaryRes, trendRes, compositionRes, compareRes] = await Promise.all([
      dashboardApi.summary(),
      dashboardApi.trend(7),
      dashboardApi.composition('week'),
      dashboardApi.classCompare('week')
    ])

    summary.value = {
      totalReduction: Number(summaryRes.totalReduction || 0),
      totalPoints: Number(summaryRes.totalPoints || 0),
      studentCount: Number(summaryRes.studentCount || 0),
      approvedCount: Number(summaryRes.approvedCount || 0),
      pendingCount: Number(summaryRes.pendingCount || 0)
    }

    await nextTick()

    initChart(trendRef.value, {
      title: { text: '近 7 日减排趋势' },
      tooltip: { trigger: 'axis' },
      legend: { data: ['减排量(kg)', '积分'], bottom: 0 },
      xAxis: { type: 'category', data: trendRes.dates || [] },
      yAxis: [
        { type: 'value', name: 'kg' },
        { type: 'value', name: '积分' }
      ],
      series: [
        {
          name: '减排量(kg)',
          type: 'line',
          smooth: true,
          data: trendRes.reduction || []
        },
        {
          name: '积分',
          type: 'bar',
          yAxisIndex: 1,
          data: trendRes.points || []
        }
      ]
    })

    initChart(structureRef.value, {
      title: { text: '低碳行为结构占比' },
      tooltip: { trigger: 'item', formatter: '{b}: {c} kg ({d}%)' },
      series: [
        {
          type: 'pie',
          radius: '60%',
          data: (compositionRes || []).map(x => ({
            name: x.name,
            value: x.value
          }))
        }
      ]
    })

    const compareList = Array.isArray(compareRes) ? compareRes : []
    initChart(compareRef.value, {
      title: { text: '班级减排对比' },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: compareList.map(x => x.name || x.className || '班级') },
      yAxis: { type: 'value', name: 'kg' },
      series: [
        {
          type: 'bar',
          data: compareList.map(x => x.reduction || x.value || 0)
        }
      ]
    })
  } catch (err) {
    errorMsg.value = err.message || '看板数据加载失败'
  } finally {
    loading.value = false
  }
}

function handleResize() {
  charts.forEach(c => c.resize())
}

onMounted(loadDashboard)
onMounted(() => window.addEventListener('resize', handleResize))
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  charts.forEach(c => c.dispose())
  charts = []
})
</script>

<template>
  <div>
    <h2>数据看板</h2>
    <p class="sub">图表数据来自后端真实统计接口；班级对比因后端暂未建 class 表显示空态。</p>

    <el-alert
      v-if="errorMsg"
      :title="errorMsg"
      type="error"
      show-icon
      class="mb"
    >
      <template #default>
        <el-button size="small" type="primary" @click="loadDashboard">重试</el-button>
      </template>
    </el-alert>

    <el-skeleton v-if="loading" :rows="6" animated />

    <template v-else-if="!errorMsg">
      <el-row :gutter="20">
        <el-col :span="6"><el-card class="stat-card"><div class="label">累计减排</div><div class="value">{{ summary.totalReduction }} kg</div></el-card></el-col>
        <el-col :span="6"><el-card class="stat-card"><div class="label">累计积分</div><div class="value">{{ summary.totalPoints }}</div></el-card></el-col>
        <el-col :span="6"><el-card class="stat-card"><div class="label">学生人数</div><div class="value">{{ summary.studentCount }}</div></el-card></el-col>
        <el-col :span="6"><el-card class="stat-card"><div class="label">已通过 / 待审核</div><div class="value">{{ summary.approvedCount }} / {{ summary.pendingCount }}</div></el-card></el-col>
      </el-row>

      <el-alert
        class="mt"
        type="info"
        :closable="false"
        show-icon
        title="班级榜暂未接入"
        description="后端目前没有 class 表，class-compare 返回空列表，前端不展示假排名。"
      />

      <el-row :gutter="20" class="mt">
        <el-col :span="12"><div ref="trendRef" class="chart" /></el-col>
        <el-col :span="12"><div ref="structureRef" class="chart" /></el-col>
      </el-row>
      <el-row :gutter="20" class="mt">
        <el-col :span="24"><div ref="compareRef" class="chart" /></el-col>
      </el-row>
    </template>
  </div>
</template>

<style scoped>
.sub { color: #616161; margin: 8px 0 20px; }
.mb { margin-bottom: 16px; }
.mt { margin-top: 20px; }
.stat-card { text-align: center; }
.stat-card .label { color: #616161; font-size: 14px; }
.stat-card .value { color: #1f5e46; font-size: 24px; font-weight: bold; margin-top: 8px; }
.chart { height: 320px; background: #fff; border-radius: 8px; }
</style>
