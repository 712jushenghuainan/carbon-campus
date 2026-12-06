<script setup>
// 排行榜：个人/宿舍/班级三个 Tab，前三名视觉强调
// A 的排行榜接口尚未提供，用 Mock 数据
import { ref } from 'vue'

const activeTab = ref('personal')
const rankingData = {
  personal: [
    { name: '张同学', score: 520 }, { name: '李同学', score: 480 }, { name: '王同学', score: 430 },
    { name: '赵同学', score: 390 }, { name: '陈同学', score: 350 }
  ],
  dorm: [
    { name: '3栋 201', score: 2100 }, { name: '3栋 205', score: 1980 }, { name: '5栋 108', score: 1750 }
  ],
  class: [
    { name: '软件工程1班', score: 8600 }, { name: '软件工程2班', score: 8200 }, { name: '计算机1班', score: 7800 }
  ]
}
function medalClass(index) {
  return ['gold', 'silver', 'bronze'][index] || ''
}
</script>

<template>
  <div>
    <h2>排行榜</h2>
    <el-tabs v-model="activeTab">
      <el-tab-pane label="个人榜" name="personal" />
      <el-tab-pane label="宿舍榜" name="dorm" />
      <el-tab-pane label="班级榜" name="class" />
    </el-tabs>

    <el-card>
      <div v-for="(item, index) in rankingData[activeTab]" :key="item.name" class="rank-row" :class="medalClass(index)">
        <span class="rank-no">{{ index + 1 }}</span>
        <span class="rank-name">{{ item.name }}</span>
        <span class="rank-score">{{ item.score }} 分</span>
      </div>
    </el-card>
    <p class="note">说明：当前为演示数据，A 的排行榜接口就绪后将替换为真实数据。</p>
  </div>
</template>

<style scoped>
.rank-row { display: flex; align-items: center; padding: 12px 16px; border-bottom: 1px solid #eee; }
.rank-no { width: 36px; font-size: 18px; font-weight: bold; color: #616161; }
.rank-name { flex: 1; }
.rank-score { color: #1f5e46; font-weight: bold; }
.gold { background: #fff8e1; }
.gold .rank-no { color: #d4a017; }
.silver { background: #f5f5f5; }
.silver .rank-no { color: #909399; }
.bronze { background: #fff3e8; }
.bronze .rank-no { color: #b87333; }
.note { color: #9e9e9e; font-size: 12px; margin-top: 12px; }
</style>
