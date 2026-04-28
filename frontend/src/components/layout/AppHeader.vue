<template>
  <header class="app-header" :class="{ 'is-sticky': isSticky }">
    <div class="header-container">
      <div class="logo" @click="goHome">
        <el-icon class="logo-icon"><PawPrint /></el-icon>
        <span class="logo-text">爱心领养</span>
      </div>

      <nav class="nav-menu" v-if="!isMobile">
        <router-link 
          v-for="item in navItems" 
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ 'is-active': isActiveRoute(item.path) }"
        >
          {{ item.name }}
        </router-link>
      </nav>

      <div class="header-actions">
        <div class="lang-selector">
          <el-select v-model="currentLang" @change="handleLangChange" size="small" class="lang-select">
            <el-option label="中文" value="zh" />
            <el-option label="English" value="en" />
            <el-option label="日本語" value="ja" />
          </el-select>
        </div>

        <template v-if="userStore.isLoggedIn">
          <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="notification-badge">
            <el-button text @click="goToNotifications">
              <el-icon class="action-icon"><Bell /></el-icon>
            </el-button>
          </el-badge>

          <el-dropdown @command="handleCommand" trigger="click">
            <div class="user-dropdown">
              <el-avatar :size="36" class="user-avatar">
                <img :src="userStore.profile?.avatar || defaultAvatar" alt="avatar" />
              </el-avatar>
              <span class="username" v-if="!isMobile">{{ userStore.user?.username }}</span>
              <el-icon class="dropdown-icon"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item command="applications">
                  <el-icon><Document /></el-icon>
                  我的申请
                </el-dropdown-item>
                <el-dropdown-item command="posts">
                  <el-icon><ChatDotRound /></el-icon>
                  我的帖子
                </el-dropdown-item>
                <el-dropdown-item command="donations">
                  <el-icon><Money /></el-icon>
                  我的捐赠
                </el-dropdown-item>
                <el-dropdown-item command="notifications">
                  <el-icon><Bell /></el-icon>
                  消息中心
                </el-dropdown-item>
                <el-dropdown-item divided v-if="userStore.isAdmin" command="admin">
                  <el-icon><Setting /></el-icon>
                  管理后台
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>

        <template v-else>
          <el-button text @click="goToLogin" class="login-btn">登录</el-button>
          <el-button type="primary" @click="goToRegister" class="register-btn">注册</el-button>
        </template>

        <el-button text @click="toggleMobileMenu" class="mobile-menu-btn" v-if="isMobile">
          <el-icon v-if="!showMobileMenu"><Menu /></el-icon>
          <el-icon v-else><Close /></el-icon>
        </el-button>
      </div>
    </div>

    <div class="mobile-menu" v-if="showMobileMenu && isMobile">
      <router-link 
        v-for="item in navItems" 
        :key="item.path"
        :to="item.path"
        class="mobile-nav-item"
        @click="showMobileMenu = false"
      >
        {{ item.name }}
      </router-link>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useI18nStore } from '@/stores/i18n'
import api from '@/api'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const i18nStore = useI18nStore()

const isSticky = ref(false)
const isMobile = ref(window.innerWidth < 768)
const showMobileMenu = ref(false)
const unreadCount = ref(0)
const currentLang = ref(i18nStore.currentLang)

const defaultAvatar = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=default%20user%20avatar%20icon%20simple%20circle&image_size=square'

const navItems = [
  { path: '/', name: '首页' },
  { path: '/pets', name: '领养中心' },
  { path: '/community', name: '社区' },
  { path: '/donation', name: '公益捐赠' },
  { path: '/activities', name: '活动中心' }
]

const isActiveRoute = (path) => {
  if (path === '/') {
    return route.path === '/'
  }
  return route.path.startsWith(path)
}

const handleScroll = () => {
  isSticky.value = window.scrollY > 50
}

const handleResize = () => {
  isMobile.value = window.innerWidth < 768
  if (!isMobile.value) {
    showMobileMenu.value = false
  }
}

const toggleMobileMenu = () => {
  showMobileMenu.value = !showMobileMenu.value
}

const fetchUnreadCount = async () => {
  if (!userStore.isLoggedIn) return
  
  try {
    const response = await api.notification.getUnreadCount()
    unreadCount.value = response.total_unread
  } catch (error) {
    console.error('Failed to fetch unread count:', error)
  }
}

const handleLangChange = (val) => {
  i18nStore.setLang(val)
}

const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'applications':
      router.push('/adoption/my-applications')
      break
    case 'posts':
      router.push('/community')
      break
    case 'donations':
      router.push('/donation/my-donations')
      break
    case 'notifications':
      router.push('/notifications')
      break
    case 'admin':
      router.push('/admin')
      break
    case 'logout':
      userStore.logout()
      break
  }
}

const goHome = () => router.push('/')
const goToLogin = () => router.push('/login')
const goToRegister = () => router.push('/register')
const goToNotifications = () => router.push('/notifications')

watch(
  () => userStore.isLoggedIn,
  () => {
    if (userStore.isLoggedIn) {
      fetchUnreadCount()
    }
  }
)

onMounted(() => {
  window.addEventListener('scroll', handleScroll)
  window.addEventListener('resize', handleResize)
  
  if (userStore.isLoggedIn) {
    fetchUnreadCount()
  }
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
.app-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: transparent;
  transition: all 0.3s ease;

  &.is-sticky {
    background: rgba(255, 255, 255, 0.98);
    backdrop-filter: blur(10px);
    box-shadow: 0 2px 20px rgba(0, 0, 0, 0.08);

    .logo-text {
      color: #303133;
    }

    .logo-icon {
      color: #667eea;
    }

    .nav-item {
      color: #606266;

      &:hover,
      &.is-active {
        color: #667eea;
      }
    }

    .action-icon {
      color: #606266;
    }
  }
}

.header-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.logo-icon {
  font-size: 32px;
  color: white;
  transition: color 0.3s ease;
}

.logo-text {
  font-size: 22px;
  font-weight: 700;
  color: white;
  transition: color 0.3s ease;
}

.nav-menu {
  display: flex;
  gap: 40px;
}

.nav-item {
  position: relative;
  font-size: 15px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.9);
  text-decoration: none;
  transition: color 0.3s ease;

  &:hover,
  &.is-active {
    color: white;
  }

  &::after {
    content: '';
    position: absolute;
    bottom: -4px;
    left: 0;
    right: 0;
    height: 2px;
    background: white;
    transform: scaleX(0);
    transition: transform 0.3s ease;
  }

  &.is-active::after {
    transform: scaleX(1);
  }
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.lang-selector {
  .lang-select {
    width: 100px;
  }
}

.action-icon {
  font-size: 22px;
  color: rgba(255, 255, 255, 0.9);
  transition: color 0.3s ease;
}

.notification-badge {
  :deep(.el-badge__content) {
    background: #f56c6c;
  }
}

.login-btn,
.register-btn {
  font-size: 14px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.9);
}

.register-btn {
  background: white;
  border-color: white;
  color: #667eea;
  border-radius: 20px;
  padding: 8px 20px;
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 20px;
  transition: background 0.3s ease;

  &:hover {
    background: rgba(255, 255, 255, 0.1);
  }
}

.user-avatar {
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.username {
  font-size: 14px;
  font-weight: 500;
  color: white;
}

.dropdown-icon {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.7);
}

.mobile-menu-btn {
  padding: 8px;

  .el-icon {
    font-size: 24px;
    color: white;
  }
}

.mobile-menu {
  background: white;
  padding: 10px 20px 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.mobile-nav-item {
  display: block;
  padding: 12px 0;
  font-size: 15px;
  color: #606266;
  text-decoration: none;
  border-bottom: 1px solid #f0f2f5;

  &:last-child {
    border-bottom: none;
  }
}

@media (max-width: 768px) {
  .nav-menu {
    display: none;
  }

  .login-btn,
  .register-btn,
  .lang-selector,
  .user-dropdown .username,
  .notification-badge {
    display: none;
  }

  .logo-text {
    font-size: 18px;
  }
}
</style>
