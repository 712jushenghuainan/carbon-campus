// 路由配置：9 个页面的入口
// 路由守卫：未登录拦截；按角色跳不同首页（真正权限判断在后端，前端只做体验）
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'
import MainLayout from '../layouts/MainLayout.vue'

const routes = [
  { path: '/', redirect: '/home' },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { public: true, title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { public: true, title: '注册' }
  },
  {
    // 需要登录的页面统一嵌套在主布局里（左侧菜单 + 顶栏）
    path: '/',
    component: MainLayout,
    children: [
      {
        path: 'home',
        name: 'Home',
        component: () => import('../views/Home.vue'),
        meta: { title: '碳账户首页' }
      },
      {
        path: 'checkin',
        name: 'CheckIn',
        component: () => import('../views/CheckIn.vue'),
        meta: { title: '低碳打卡' }
      },
      {
        path: 'records',
        name: 'Records',
        component: () => import('../views/Records.vue'),
        meta: { title: '打卡记录' }
      },
      {
        path: 'review',
        name: 'Review',
        component: () => import('../views/Review.vue'),
        meta: { title: '审核工作台', roles: ['reviewer', 'admin'] }
      },
      {
        path: 'ranking',
        name: 'Ranking',
        component: () => import('../views/Ranking.vue'),
        meta: { title: '排行榜' }
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '数据看板', roles: ['admin'] }
      },
      {
        path: 'tasks',
        name: 'Tasks',
        component: () => import('../views/Tasks.vue'),
        meta: { title: '任务中心', roles: ['student', 'reviewer', 'admin'] }
      },
      {
        path: 'ai',
        name: 'AiAssistant',
        component: () => import('../views/AiAssistant.vue'),
        meta: { title: 'AI 助手', roles: ['student', 'reviewer', 'admin'] }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局前置守卫：未登录跳登录页；角色不符跳首页
router.beforeEach((to) => {
  const userStore = useUserStore()
  // 登录页放行
  if (to.meta.public) {
    return true
  }
  // 未登录：跳登录页，并记录想去哪，登录后跳回来
  if (!userStore.isLoggedIn) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  // 角色限制：如果页面声明了 roles，且当前角色不在其中
  if (to.meta.roles && !to.meta.roles.includes(userStore.role)) {
    return { path: '/home' }
  }
  return true
})

export default router
