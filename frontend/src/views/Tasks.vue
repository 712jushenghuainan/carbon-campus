<script setup>
// 任务中心：接口确认前只展示空态，不展示假数据
const emptyText = '接口未就绪，暂无真实任务数据'
</script>

<template>
  <div class="page">
    <h2>任务中心</h2>

    <el-alert
      title="GET /tasks、POST /tasks/{id}/join 待 A 确认后接入；当前不展示假数据。"
      type="info"
      show-icon
      :closable="false"
    />

    <el-card class="mt">
      <template #header>任务列表（待接口）</template>

      <el-table :data="[]" border style="width: 100%">
        <el-table-column prop="title" label="任务名称" />
        <el-table-column prop="status" label="状态" width="120" />
        <el-table-column prop="progress" label="进度" width="120" />
        <el-table-column label="操作" width="180">
          <template #default>
            <el-button size="small" disabled>报名/取消</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty :description="emptyText" />
    </el-card>
  </div>
</template>

<style scoped>
.mt { margin-top: 16px; }
</style>
