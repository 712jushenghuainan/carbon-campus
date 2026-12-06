<script setup>
// 排行榜：个人/宿舍/班级三个 Tab，前三名视觉强调
// 个人榜读本机真实打卡记录（已审核通过的按学号聚合积分，公式与后端一致）；
// 后端暂无排行榜接口，宿舍榜/班级榜无真实数据来源，明确显示空态而不是假数据。
import { ref, onMounted } from 'vue'

const activeTab = ref('personal')
const loading = ref(true)
const personalList = ref([])

// 测试账号姓名映射（来自 backend/sql/seed.sql），没有映射的显示学号
const nameMap = {
  '20240001': '张三',
  '20240002': '王五',
  '20240003': '孙七'
}

function loadPersonal() {
  let records = []
  try {
    records = JSON.parse(localStorage.getItem('cc_my_records') || '[]')
  } catch (e) { records = [] }

  // 只统计已审核通过的打卡，按学号聚合
  const byStudent = {}
  records.forEach(r => {
    if (r.status !== 'approved') return
    const sid = r.studentId || '未知学号'
    if (!byStudent[sid]) {
      byStudent[sid] = { studentId: sid, name: nameMap[sid] || r.username || sid, points: 0, count: 0 }
    }
    // 积分公式与后端 carbon_calc.calculate_points 一致：round(100 * reduction)
    byStudent[sid].points += Math.max(0, Math.round(100 * Number(r.reduction || 0)))
    byStudent[sid].count += 1
  })

  personalList.value = Object.values(byStudent).sort((a, b) => b.points - a.points)
}

onMounted(async () => {
  // 留一点加载态演示时间
  await new Promise(resolve => setTimeout(resolve, 200))
  loadPersonal()
  loading.value = false
})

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

    <!-- 个人榜：本机真实数据 -->
    <template v-if="activeTab === 'personal'">
      <el-skeleton v-if="loading" :rows="4" animated />
      <el-empty v-else-if="!personalList.length" description="暂无已通过的打卡记录，学生打卡并审核通过后这里会自动更新" />
      <el-card v-else>
        <div v-for="(item, index) in personalList" :key="item.studentId" class="rank-row" :class="medalClass(index)">
          <span class="rank-no">{{ index + 1 }}</span>
          <span class="rank-name">{{ item.name }} <small class="sid">{{ item.studentId }}</small></span>
          <span class="rank-score">{{ item.points }} 分</span>
        </div>
      </el-card>
      <p class="note">数据来源：本机已审核通过的打卡记录，积分按后端公式（减排量 × 100 取整）自动统计。审核通过后会立即更新。</p>
    </template>

    <!-- 宿舍榜 / 班级榜：后端无接口，明确空态，不造假数据 -->
    <template v-else>
      <el-empty :description="activeTab === 'dorm' ? '宿舍榜需要后端接口，当前暂无数据' : '班级榜需要后端接口，当前暂无数据'" />
      <p class="note">该榜单依赖后端统计数据接口，A 补齐接口后即可接入真实数据。</p>
    </template>
  </div>
</template>

<style scoped>
.rank-row { display: flex; align-items: center; padding: 12px 16px; border-bottom: 1px solid #eee; }
.rank-no { width: 36px; font-size: 18px; font-weight: bold; color: #616161; }
.rank-name { flex: 1; }
.sid { color: #9e9e9e; font-size: 12px; margin-left: 6px; }
.rank-score { color: #1f5e46; font-weight: bold; }
.gold { background: #fff8e1; }
.gold .rank-no { color: #d4a017; }
.silver { background: #f5f5f5; }
.silver .rank-no { color: #909399; }
.bronze { background: #fff3e8; }
.bronze .rank-no { color: #b87333; }
.note { color: #9e9e9e; font-size: 12px; margin-top: 12px; line-height: 1.7; }
</style>
