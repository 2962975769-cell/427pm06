import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/pets',
    name: 'PetList',
    component: () => import('@/views/pets/PetList.vue'),
    meta: { title: '宠物列表' }
  },
  {
    path: '/pets/:id',
    name: 'PetDetail',
    component: () => import('@/views/pets/PetDetail.vue'),
    meta: { title: '宠物详情' }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/Login.vue'),
    meta: { title: '登录', guest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/auth/Register.vue'),
    meta: { title: '注册', guest: true }
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('@/views/auth/ForgotPassword.vue'),
    meta: { title: '忘记密码', guest: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/user/Profile.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  {
    path: '/profile/verification',
    name: 'Verification',
    component: () => import('@/views/user/Verification.vue'),
    meta: { title: '实名认证', requiresAuth: true }
  },
  {
    path: '/adoption/apply/:petId',
    name: 'ApplyAdoption',
    component: () => import('@/views/adoption/ApplyAdoption.vue'),
    meta: { title: '申请领养', requiresAuth: true }
  },
  {
    path: '/adoption/my-applications',
    name: 'MyApplications',
    component: () => import('@/views/adoption/MyApplications.vue'),
    meta: { title: '我的申请', requiresAuth: true }
  },
  {
    path: '/adoption/application/:id',
    name: 'ApplicationDetail',
    component: () => import('@/views/adoption/ApplicationDetail.vue'),
    meta: { title: '申请详情', requiresAuth: true }
  },
  {
    path: '/community',
    name: 'Community',
    component: () => import('@/views/community/Community.vue'),
    meta: { title: '社区' }
  },
  {
    path: '/community/post/:id',
    name: 'PostDetail',
    component: () => import('@/views/community/PostDetail.vue'),
    meta: { title: '帖子详情' }
  },
  {
    path: '/community/create',
    name: 'CreatePost',
    component: () => import('@/views/community/CreatePost.vue'),
    meta: { title: '发布帖子', requiresAuth: true }
  },
  {
    path: '/donation',
    name: 'Donation',
    component: () => import('@/views/donation/Donation.vue'),
    meta: { title: '公益捐赠' }
  },
  {
    path: '/donation/my-donations',
    name: 'MyDonations',
    component: () => import('@/views/donation/MyDonations.vue'),
    meta: { title: '我的捐赠', requiresAuth: true }
  },
  {
    path: '/activities',
    name: 'Activities',
    component: () => import('@/views/activities/Activities.vue'),
    meta: { title: '活动中心' }
  },
  {
    path: '/notifications',
    name: 'Notifications',
    component: () => import('@/views/user/Notifications.vue'),
    meta: { title: '消息中心', requiresAuth: true }
  },
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: () => import('@/views/admin/Dashboard.vue'),
    meta: { title: '管理后台', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/users',
    name: 'AdminUsers',
    component: () => import('@/views/admin/Users.vue'),
    meta: { title: '用户管理', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/pets',
    name: 'AdminPets',
    component: () => import('@/views/admin/Pets.vue'),
    meta: { title: '宠物管理', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/pet/create',
    name: 'AdminCreatePet',
    component: () => import('@/views/admin/PetForm.vue'),
    meta: { title: '添加宠物', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/pet/edit/:id',
    name: 'AdminEditPet',
    component: () => import('@/views/admin/PetForm.vue'),
    meta: { title: '编辑宠物', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/applications',
    name: 'AdminApplications',
    component: () => import('@/views/admin/Applications.vue'),
    meta: { title: '申请审核', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/verifications',
    name: 'AdminVerifications',
    component: () => import('@/views/admin/Verifications.vue'),
    meta: { title: '认证审核', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/reports',
    name: 'AdminReports',
    component: () => import('@/views/admin/Reports.vue'),
    meta: { title: '数据报表', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/logs',
    name: 'AdminLogs',
    component: () => import('@/views/admin/Logs.vue'),
    meta: { title: '操作日志', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '页面不存在' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  
  document.title = to.meta.title ? `${to.meta.title} - 爱心领养` : '爱心领养'
  
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    next({
      name: 'Login',
      query: { redirect: to.fullPath }
    })
    return
  }
  
  if (to.meta.guest && userStore.isLoggedIn) {
    next({ name: 'Home' })
    return
  }
  
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    next({ name: 'Home' })
    return
  }
  
  next()
})

export default router
