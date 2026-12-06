<script setup>
import { ref } from 'vue'

const question = ref('')
const tip = ref('AI 接口未确认，当前不会发送请求；也不会展示伪造回答。')

function onSend() {
  tip.value = '请等 A 确认 GET /ai/weekly、POST /ai/chat 后再启用发送。'
}
</script>

<template>
  <div class="page">
    <h2>AI 助手</h2>

    <el-alert
      :title="tip"
      type="info"
      show-icon
      :closable="false"
    />

    <el-card class="mt">
      <el-tabs>
        <el-tab-pane label="周报">
          <el-button disabled>生成周报（待接口）</el-button>
          <el-empty description="GET /ai/weekly 待接入" />
        </el-tab-pane>

        <el-tab-pane label="问答">
          <el-input
            v-model="question"
            type="textarea"
            :rows="4"
            placeholder="接口就绪后可输入问题"
          />
          <el-button class="mt" type="primary" disabled @click="onSend">
            发送（待接口）
          </el-button>
          <el-empty description="POST /ai/chat 待接入" />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<style scoped>
.mt { margin-top: 16px; }
</style>
