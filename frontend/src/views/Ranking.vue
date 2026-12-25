<script setup>
// 排行榜：真实接口 GET /api/v1/leaderboards?type=&period=
// 已删除 localStorage 聚合和写死姓名映射；个人/宿舍/班级数据全部来自后端。
import { ref, onMounted, watch } from 'vue'
import { leaderboardApi } from '../api'

const activeTab = ref('personal')
const period = ref('week')
const loading = ref(true)
const errorMsg = ref('')
const list = ref([])

async function loadRanking() {
  loading.value = true
  errorMsg.value = ''
  try {
    const data = await leaderboardApi.list({ type: activeTab.value, period: period.value })
    list.value = Array.isArray(data) ? data : []
  } catch (err) {
    errorMsg.value = err.message || '排行榜加载失败'
  } finally {
    loading.value = false
  }
}

watch([activeTab, period], loadRanking)
onMounted(loadRanking)

function medalClass(index) {
  return ['gold', 'silver', 'bronze'][index] || ''
}
</script>

<template>
  <div>
    <h2>排行榜</h2>

    <div class="toolbar">
      <!-- 只靠 watch([activeTab, period]) 触发一次请求，避免 @change 造成重复请求 -->
      <el-radio-group v-model="period">
        <el-radio-button value="week">周榜</el-radio-button>
        <el-radio-button value="month">月榜</el-radio-button>
      </el-radio-group>
    </div>

    <el-tabs v-model="activeTab">
      <el-tab-pane label="个人榜" name="personal" />
      <el-tab-pane label="宿舍榜" name="dorm" />
      <el-tab-pane label="班级榜" name="class" />
    </el-tabs>

    <el-alert
      v-if="errorMsg"
      :title="errorMsg"
      type="error"
      show-icon
      class="mb"
    >
      <template #default>
        <el-button size="small" type="primary" @click="loadRanking">重试</el-button>
      </template>
    </el-alert>

    <el-skeleton v-if="loading" :rows="4" animated />

    <template v-else-if="!errorMsg">
      <el-empty
        v-if="!list.length"
        :description="activeTab === 'class' ? '班级榜暂未接入班级表，当前无数据' : '当前周期暂无榜单数据'"
      />

      <el-card v-else>
        <div v-for="(item, index) in list" :key="index" class="rank-row" :class="medalClass(index)">
          <span class="rank-no">{{ item.rank || index + 1 }}</span>
          <span class="rank-name">
            {{ item.name || item.studentId || `宿舍 ${item.dormId || ''}` }}
            <small v-if="item.studentId" class="sid">{{ item.studentId }}</small>
            <small v-if="item.count != null" class="sid">完成 {{ item.count }} 次</small>
            <small v-if="item.memberCount != null" class="sid">{{ item.memberCount }} 人</small>
          </span>
          <span class="rank-score">{{ item.points }} 分</span>
        </div>
      </el-card>

      <p class="note">数据来源：后端积分流水统计。班级榜目前因后端未建 class 表返回空列表，不展示假数据。</p>
    </template>
  </div>
</template>

<style scoped>
.toolbar { margin-bottom: 12px; }
.mb { margin-bottom: 16px; }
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
