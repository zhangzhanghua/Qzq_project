import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, logout, getUserInfo } from '@/api/auth'
import router from '@/router'

interface UserInfo {
  id: number
  username: string
  real_name: string
  role: {
    id: number
    name: string
    code: string
    level: number
  }
  organization: {
    id: number
    name: string
    code: string
    level: number
  }
  is_superadmin: boolean
}

export const useUserStore = defineStore('user', () => {
  const token = ref<string>(localStorage.getItem('token') || '')
  const userInfo = ref<UserInfo | null>(null)
  
  const isLoggedIn = computed(() => !!token.value)
  const userRole = computed(() => userInfo.value?.role?.code || '')
  const userRoleLevel = computed(() => userInfo.value?.role?.level || 0)
  const isSuperAdmin = computed(() => userInfo.value?.is_superadmin || false)
  
  // 登录
  async function loginAction(username: string, password: string) {
    try {
      const response = await login({ username, password })
      token.value = response.access_token
      userInfo.value = response.user_info
      localStorage.setItem('token', response.access_token)
      return response
    } catch (error) {
      throw error
    }
  }
  
  // 获取用户信息
  async function getUserInfoAction() {
    try {
      const response = await getUserInfo()
      userInfo.value = response
      return response
    } catch (error) {
      throw error
    }
  }
  
  // 登出
  async function logoutAction(skipApi = false) {
    try {
      if (!skipApi) {
        await logout()
      }
    } catch (error) {
      // 忽略登出错误
    } finally {
      token.value = ''
      userInfo.value = null
      localStorage.removeItem('token')
      router.push({ name: 'Login' })
    }
  }
  
  // 检查权限
  function hasPermission(permission: string) {
    if (isSuperAdmin.value) return true
    // 这里可以扩展更复杂的权限检查逻辑
    return true
  }
  
  return {
    token,
    userInfo,
    isLoggedIn,
    userRole,
    userRoleLevel,
    isSuperAdmin,
    loginAction,
    getUserInfoAction,
    logoutAction,
    hasPermission,
  }
})
