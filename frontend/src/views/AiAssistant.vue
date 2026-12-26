<script setup>
// AI 助手：对接 A 在 develop 分支新增的 AI 接口
// - 周报：POST /api/v1/ai/weekly-report
// - 问答：POST /api/v1/ai/chat
// 当前后端是规则模板（source=rule），不是大模型生成，页面必须明确标注。
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { aiApi } from '../api'

const activeTab = ref('weekly')
const weekly = ref(null)
const answer = ref('')
const question = ref('')
const weeklyLoading = ref(false)
const chatLoading = ref(false)
const weeklyError = ref('')
const chatError = ref('')

// 个人榜口径：前端不展示宿舍榜/班级榜，因此周报建议也过滤掉宿舍、班级、室友相关文案
const irrelevantWords = ['宿舍', '班级', '室友']
const safeSuggestions = computed(() =>
  (weekly.value?.suggestions || []).filter(
    item => !irrelevantWords.some(word => String(item).includes(word))
  )
)

function tagType(source, degraded) {
  return source === 'rule' || degraded ? 'warning' : 'success'
}

function sourceText(source, degraded) {
  return source === 'rule' || degraded ? '规则建议，未调用大模型' : '智能生成'
}

async function generateWeekly() {
  weeklyLoading.value = true
  weeklyError.value = ''
  try {
    weekly.value = await aiApi.weeklyReport()
  } catch (err) {
    weeklyError.value = err.message || '周报生成失败，请稍后重试'
  } finally {
    weeklyLoading.value = false
  }
}

async function sendQuestion() {
  const text = question.value.trim()
  if (!text) {
    ElMessage.warning('请输入你的问题')
    return
  }
  chatLoading.value = true
  chatError.value = ''
  try {
    const res = await aiApi.chat(text)
    answer.value = res && res.answer ? res.answer : ''
    if (!answer.value) chatError.value = '接口未返回回答内容'
  } catch (err) {
    chatError.value = err.message || '问答失败，请稍后重试'
  } finally {
    chatLoading.value = false
  }
}
</script>

<template>
  <div>
    <h2>AI 助手</h2>
    <p class="sub">根据你的真实打卡与积分数据生成周报，或回答低碳行动相关问题。</p>

    <el-alert
      type="info"
      show-icon
      :closable="false"
      class="mb"
      title="当前为规则模板版本"
      description="后端 source=rule、degraded=true 时会标注“规则建议，未调用大模型”，不会冒充大模型生成。"
    />

    <el-tabs v-model="activeTab">
      <el-tab-pane label="低碳周报" name="weekly">
        <el-card>
          <el-button type="primary" :loading="weeklyLoading" @click="generateWeekly">
            生成我的周报
          </el-button>

          <el-alert
            v-if="weeklyError"
            :title="weeklyError"
            type="error"
            show-icon
            class="mt"
          >
            <template #default>
              <el-button size="small" type="primary" @click="generateWeekly">重试</el-button>
            </template>
          </el-alert>

          <el-empty v-else-if="!weekly" description="点击上方按钮生成周报" />

          <template v-else>
            <div class="source-row">
              <el-tag :type="tagType(weekly.source, weekly.degraded)">
                {{ sourceText(weekly.source, weekly.degraded) }}
              </el-tag>
              <span class="time">生成时间：{{ weekly.generatedAt || '—' }}</span>
            </div>

            <el-alert
              :title="weekly.report || '暂无周报内容'"
              type="success"
              show-icon
              :closable="false"
              class="mt"
            />

            <el-row :gutter="20" class="mt">
              <el-col :span="12">
                <el-card header="本周亮点">
                  <ul>
                    <li v-for="(item, index) in weekly.highlights || []" :key="index">{{ item }}</li>
                  </ul>
                  <el-empty v-if="!(weekly.highlights || []).length" description="暂无亮点数据" :image-size="60" />
                </el-card>
              </el-col>
              <el-col :span="12">
                <el-card header="改进建议">
                  <ul>
                    <li v-for="(item, index) in safeSuggestions" :key="index">{{ item }}</li>
                  </ul>
                  <el-empty v-if="!safeSuggestions.length" description="暂无建议数据" :image-size="60" />
                </el-card>
              </el-col>
            </el-row>
          </template>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="低碳问答" name="chat">
        <el-card>
          <el-input
            v-model="question"
            type="textarea"
            :rows="4"
            maxlength="500"
            show-word-limit
            placeholder="例如：怎么减少碳排放？积分是怎么算的？任务怎么报名？"
            @keyup.ctrl.enter="sendQuestion"
          />
          <div class="actions">
            <el-button type="primary" :loading="chatLoading" @click="sendQuestion">发送</el-button>
            <span class="hint">Ctrl + Enter 快速发送</span>
          </div>

          <el-alert
            v-if="chatError"
            :title="chatError"
            type="error"
            show-icon
            class="mt"
          >
            <template #default>
              <el-button size="small" type="primary" @click="sendQuestion">重试</el-button>
            </template>
          </el-alert>

          <el-empty v-else-if="!answer" description="还没有回答，输入问题试试" />

          <el-alert
            v-else
            :title="answer"
            type="success"
            show-icon
            :closable="false"
            class="mt"
          />
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<style scoped>
.sub { color: #616161; margin: 8px 0 20px; }
.mb { margin-bottom: 16px; }
.mt { margin-top: 16px; }
.actions { margin-top: 12px; display: flex; align-items: center; gap: 12px; }
.hint { color: #9e9e9e; font-size: 12px; }
.source-row { display: flex; justify-content: space-between; align-items: center; margin-top: 16px; }
.time { color: #9e9e9e; font-size: 12px; }
ul { margin: 0; padding-left: 20px; color: #424242; line-height: 1.8; }
</style>
