<script setup>
// 主布局：左侧菜单 + 顶部栏 + 内容区
// 菜单按角色显示：学生看到打卡相关，审核员看到审核，管理员看到看板
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// 窄屏用抽屉菜单替代固定侧边栏，避免 390px 视口下内容被挤压
const isMobile = ref(typeof window !== 'undefined' && window.innerWidth <= 768)
const drawerVisible = ref(false)
function syncViewport() {
  isMobile.value = window.innerWidth <= 768
  if (!isMobile.value) drawerVisible.value = false
}
onMounted(() => window.addEventListener('resize', syncViewport))
onUnmounted(() => window.removeEventListener('resize', syncViewport))

// 所有菜单项，按角色过滤
const allMenus = [
  { path: '/home', title: '碳账户首页', icon: 'House', roles: ['student', 'reviewer', 'admin'] },
  { path: '/checkin', title: '低碳打卡', icon: 'EditPen', roles: ['student'] },
  { path: '/records', title: '打卡记录', icon: 'Document', roles: ['student', 'reviewer', 'admin'] },
  { path: '/review', title: '审核工作台', icon: 'Checked', roles: ['reviewer', 'admin'] },
  { path: '/ranking', title: '排行榜', icon: 'Trophy', roles: ['student', 'reviewer', 'admin'] },
  { path: '/dashboard', title: '数据看板', icon: 'DataAnalysis', roles: ['admin'] },
  { path: '/tasks', title: '任务中心', icon: 'List', roles: ['student', 'reviewer', 'admin'] },
  { path: '/ai', title: 'AI 助手', icon: 'ChatDotRound', roles: ['student', 'reviewer', 'admin'] }
]

// 当前角色能看到的菜单
const menus = allMenus.filter(m => m.roles.includes(userStore.role))

function handleCommand(command) {
  if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<template>
  <el-container class="layout" :class="{ 'is-mobile': isMobile }">
    <el-aside v-if="!isMobile" width="220px" class="aside">
      <div class="logo">
        <span class="logo-mark">C</span>
        <span>碳迹校园</span>
      </div>
      <el-menu
        :default-active="route.path"
        router
        background-color="#1f5e46"
        text-color="#d8e8df"
        active-text-color="#ffffff"
      >
        <el-menu-item v-for="m in menus" :key="m.path" :index="m.path">
          <span>{{ m.title }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        <div class="header-left">
          <button
            v-if="isMobile"
            class="menu-toggle"
            type="button"
            aria-label="打开导航菜单"
            @click="drawerVisible = true"
          >
            ☰
          </button>
          <div v-if="isMobile" class="mobile-brand">碳迹校园</div>
          <div v-else class="breadcrumb">当前页面：{{ route.meta.title || '碳迹校园' }}</div>
        </div>
        <el-dropdown @command="handleCommand">
          <span class="user-info">
            <template v-if="isMobile">{{ userStore.studentId || '—' }}</template>
            <template v-else>学号 {{ userStore.studentId || '—' }} · {{ userStore.role || '未登录' }}</template>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>

      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>

    <el-drawer
      v-if="isMobile"
      v-model="drawerVisible"
      direction="ltr"
      size="240px"
      :with-header="false"
      class="mobile-drawer"
    >
      <div class="logo">
        <span class="logo-mark">C</span>
        <span>碳迹校园</span>
      </div>
      <el-menu
        :default-active="route.path"
        router
        background-color="#1f5e46"
        text-color="#d8e8df"
        active-text-color="#ffffff"
        @select="drawerVisible = false"
      >
        <el-menu-item v-for="m in menus" :key="m.path" :index="m.path">
          <span>{{ m.title }}</span>
        </el-menu-item>
      </el-menu>
    </el-drawer>
  </el-container>
</template>

<style scoped>
.layout { min-height: 100vh; }
.aside { background: #1f5e46; }
.logo {
  height: 60px; display: flex; align-items: center; gap: 10px;
  padding: 0 20px; color: #fff; font-size: 18px; font-weight: bold;
}
.logo-mark {
  display: inline-flex; align-items: center; justify-content: center;
  width: 30px; height: 30px; border-radius: 8px; background: #fff; color: #1f5e46;
}
.header {
  display: flex; align-items: center; justify-content: space-between;
  background: #fff; border-bottom: 1px solid #e6e8e7;
}
.breadcrumb { color: #616161; }
.header-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
.user-info { cursor: pointer; color: #1f5e46; white-space: nowrap; }
.main { background: #f4f9f6; padding: 24px; }

.menu-toggle {
  border: 1px solid #d9e5de;
  background: #fff;
  color: #1f5e46;
  border-radius: 6px;
  width: 36px;
  height: 36px;
  font-size: 18px;
  line-height: 1;
  cursor: pointer;
  padding: 0;
}
.mobile-brand { font-size: 16px; font-weight: bold; color: #1f5e46; }

@media (max-width: 768px) {
  .header { padding: 0 12px !important; }
  .main { padding: 12px !important; }
}
</style>
