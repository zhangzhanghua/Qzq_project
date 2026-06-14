import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'
import { useUserStore } from '@/store/user'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录', requiresAuth: false },
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/layout/index.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '首页', icon: 'HomeFilled' },
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/users/index.vue'),
        meta: { title: '用户管理', icon: 'User', permission: 'user:list' },
      },
      {
        path: 'organizations',
        name: 'Organizations',
        component: () => import('@/views/organizations/index.vue'),
        meta: { title: '组织管理', icon: 'OfficeBuilding', permission: 'organization:list' },
      },
      {
        path: 'devices',
        name: 'Devices',
        component: () => import('@/views/devices/index.vue'),
        meta: { title: '设备管理', icon: 'Monitor', permission: 'device:list' },
      },
      {
        path: 'maintenance-templates',
        name: 'MaintenanceTemplates',
        component: () => import('@/views/maintenance-templates/index.vue'),
        meta: { title: '检修模板', icon: 'Document', permission: 'template:list' },
      },
      {
        path: 'maintenance-tasks',
        name: 'MaintenanceTasks',
        component: () => import('@/views/maintenance-tasks/index.vue'),
        meta: { title: '检修任务', icon: 'Finished', permission: 'task:list' },
      },
      {
        path: 'maintenance-records',
        name: 'MaintenanceRecords',
        component: () => import('@/views/maintenance-records/index.vue'),
        meta: { title: '检修记录', icon: 'Notebook', permission: 'record:list' },
      },
      {
        path: 'statistics',
        name: 'Statistics',
        component: () => import('@/views/statistics/index.vue'),
        meta: { title: '数据统计', icon: 'DataAnalysis', permission: 'statistics:read' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '404', requiresAuth: false },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, _from, next) => {
  NProgress.start()
  
  const title = to.meta.title as string
  if (title) {
    document.title = `${title} - 煤矿设备检修监管平台`
  }
  
  const userStore = useUserStore()
  const requiresAuth = to.meta.requiresAuth !== false
  
  if (requiresAuth && !userStore.token) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else if (to.name === 'Login' && userStore.token) {
    next({ name: 'Dashboard' })
  } else {
    next()
  }
})

router.afterEach(() => {
  NProgress.done()
})

export default router
