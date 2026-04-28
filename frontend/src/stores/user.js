import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '@/api'

export const useUserStore = defineStore('user', () => {
  const router = useRouter()
  
  const token = ref(localStorage.getItem('token') || '')
  const refreshToken = ref(localStorage.getItem('refreshToken') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const profile = ref(JSON.parse(localStorage.getItem('profile') || 'null'))
  
  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.is_admin || false)
  const isVerified = computed(() => user.value?.is_verified || false)
  
  const setTokens = (accessToken, refresh) => {
    token.value = accessToken
    refreshToken.value = refresh
    localStorage.setItem('token', accessToken)
    localStorage.setItem('refreshToken', refresh)
  }
  
  const setUser = (userData, profileData = null) => {
    user.value = userData
    profile.value = profileData
    localStorage.setItem('user', JSON.stringify(userData))
    if (profileData) {
      localStorage.setItem('profile', JSON.stringify(profileData))
    }
  }
  
  const clearAuth = () => {
    token.value = ''
    refreshToken.value = ''
    user.value = null
    profile.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('user')
    localStorage.removeItem('profile')
  }
  
  const login = async (identifier, password) => {
    try {
      const response = await api.auth.login(identifier, password)
      setTokens(response.access_token, response.refresh_token)
      setUser(response.user, response.profile)
      ElMessage.success('登录成功')
      return response
    } catch (error) {
      throw error
    }
  }
  
  const register = async (userData) => {
    try {
      const response = await api.auth.register(userData)
      setTokens(response.access_token, response.refresh_token)
      setUser(response.user)
      ElMessage.success('注册成功')
      return response
    } catch (error) {
      throw error
    }
  }
  
  const logout = async () => {
    try {
      await api.auth.logout()
    } catch (e) {
      console.error('Logout error:', e)
    } finally {
      clearAuth()
      ElMessage.success('已退出登录')
      router.push('/')
    }
  }
  
  const fetchCurrentUser = async () => {
    if (!token.value) return
    
    try {
      const response = await api.auth.getCurrentUser()
      setUser(response.user, response.profile)
    } catch (error) {
      if (error.response?.status === 401) {
        clearAuth()
      }
      throw error
    }
  }
  
  const updateProfile = async (data) => {
    try {
      await api.auth.updateUser(data)
      await fetchCurrentUser()
      ElMessage.success('更新成功')
    } catch (error) {
      throw error
    }
  }
  
  const submitVerification = async (data) => {
    try {
      const response = await api.auth.submitVerification(data)
      await fetchCurrentUser()
      ElMessage.success('认证申请已提交')
      return response
    } catch (error) {
      throw error
    }
  }
  
  return {
    token,
    refreshToken,
    user,
    profile,
    isLoggedIn,
    isAdmin,
    isVerified,
    setTokens,
    setUser,
    clearAuth,
    login,
    register,
    logout,
    fetchCurrentUser,
    updateProfile,
    submitVerification
  }
})
