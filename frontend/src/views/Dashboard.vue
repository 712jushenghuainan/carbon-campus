<script setup>
// 数据看板：ECharts 三张图（趋势折线、结构饼图、班级对比柱状）
// A 的看板接口尚未提供，用 Mock 数据；含空态兜底
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'

const trendRef = ref(null)
const structureRef = ref(null)
const compareRef = ref(null)
const hasData = ref(true) // 无数据时设为 false，展示空态
let charts = []

onMounted(async () => {
  await nextTick()
  if (!hasData.value) return
  // 趋势折线图
  const c1 = echarts.init(trendRef.value)
  c1.setOption({
    title: { text: '近 7 日减排趋势' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['周一','周二','周三','周四','周五','周六','周日'] },
    yAxis: { type: 'value', name: 'kg' },
    series: [{ type: 'line', smooth: true, data: [2.1, 3.4, 2.8, 4.2, 3.9, 5.1, 4.6] }]
  })
  // 结构饼图
  const c2 = echarts.init(structureRef.value)
  c2.setOption({
    title: { text: '行为结构占比' },
    tooltip: { trigger: 'item' },
    series: [{ type: 'pie', radius: '60%', data: [
      { value: 40, name: '步行骑行' }, { value: 25, name: '节水节电' },
      { value: 20, name: '光盘行动' }, { value: 15, name: '二手循环' }
    ]}]
  })
  // 班级对比柱状图
  const c3 = echarts.init(compareRef.value)
  c3.setOption({
    title: { text: '班级减排对比' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['软件1班','软件2班','计算机1班'] },
    yAxis: { type: 'value', name: 'kg' },
    series: [{ type: 'bar', data: [860, 820, 780] }]
  })
  charts = [c1, c2, c3]
  window.addEventListener('resize', handleResize)
})

function handleResize() {
  charts.forEach(c => c.resize())
}
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  charts.forEach(c => c.dispose())
})
</script>

<template>
  <div>
    <div class="page-header">
      <h2>数据看板</h2>
      <el-tag type="warning" size="small">Mock 占位，等待 A 的 /dashboard/stats</el-tag>
    </div>

    <el-alert
      v-if="!hasData"
      title="暂无看板数据，等后端接口就绪或先生成演示数据"
      type="info"
      show-icon
    />
    <template v-else>
      <el-row :gutter="20">
        <el-col :span="12"><div ref="trendRef" class="chart" /></el-col>
        <el-col :span="12"><div ref="structureRef" class="chart" /></el-col>
      </el-row>
      <el-row :gutter="20" style="margin-top:20px">
        <el-col :span="24"><div ref="compareRef" class="chart" /></el-col>
      </el-row>
    </template>
  </div>
</template>

<style scoped>
.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px; 
}

.chart { height: 320px; background: #fff; border-radius: 8px; }
</style>
