import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'
import { useUserStore } from '@/stores/user'

const instance = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

instance.interceptors.request.use(
  (config) => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

instance.interceptors.response.use(
  (response) => {
    return response.data
  },
  async (error) => {
    const userStore = useUserStore()
    
    if (error.response) {
      const { status, data } = error.response
      
      switch (status) {
        case 401:
          ElMessage.error('登录已过期，请重新登录')
          userStore.clearAuth()
          router.push('/login')
          break
        case 403:
          ElMessage.error(data.error || '没有权限访问')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 422:
          ElMessage.error(data.error || '数据验证失败')
          break
        case 500:
          ElMessage.error('服务器错误，请稍后再试')
          break
        default:
          if (data && data.error) {
            ElMessage.error(data.error)
          }
      }
    } else if (error.request) {
      ElMessage.error('网络错误，请检查网络连接')
    } else {
      ElMessage.error('请求出错：' + error.message)
    }
    
    return Promise.reject(error)
  }
)

const auth = {
  register: (data) => instance.post('/auth/register', data),
  login: (identifier, password) => instance.post('/auth/login', { identifier, password }),
  logout: () => instance.post('/auth/logout'),
  refresh: (refreshToken) => instance.post('/auth/refresh', {}, {
    headers: { Authorization: `Bearer ${refreshToken}` }
  }),
  getCurrentUser: () => instance.get('/auth/me'),
  updateUser: (data) => instance.put('/auth/me', data),
  changePassword: (oldPassword, newPassword) => instance.post('/auth/change-password', {
    old_password: oldPassword,
    new_password: newPassword
  }),
  submitVerification: (data) => instance.post('/auth/verification', data),
  getVerificationStatus: () => instance.get('/auth/verification'),
  forgotPassword: (identifier) => instance.post('/auth/forgot-password', { identifier }),
  resetPassword: (token, newPassword) => instance.post('/auth/reset-password', { token, new_password: newPassword }),
  thirdPartyLogin: (data) => instance.post('/auth/third-party-login', data)
}

const pets = {
  getCategories: (lang = 'zh') => instance.get('/pets/categories', { params: { lang } }),
  getPets: (params = {}) => instance.get('/pets', { params }),
  getPetDetail: (petId, lang = 'zh') => instance.get(`/pets/${petId}`, { params: { lang } }),
  likePet: (petId) => instance.post(`/pets/${petId}/like`),
  getNearbyPets: (lat, lon, radius = 50, limit = 20) => instance.get('/pets/nearby', {
    params: { lat, lon, radius, limit }
  }),
  getFeaturedPets: (limit = 10) => instance.get('/pets/featured', { params: { limit } }),
  searchPets: (q, page = 1, perPage = 20) => instance.get('/pets/search', {
    params: { q, page, per_page: perPage }
  }),
  getBreeds: (categoryId = null) => instance.get('/pets/breeds', {
    params: categoryId ? { category_id: categoryId } : {}
  })
}

const adoption = {
  submitApplication: (data) => instance.post('/adoption/apply', data),
  getMyApplications: (params = {}) => instance.get('/adoption/my-applications', { params }),
  getApplicationDetail: (applicationId) => instance.get(`/adoption/${applicationId}`),
  cancelApplication: (applicationId) => instance.post(`/adoption/${applicationId}/cancel`),
  updateApplication: (applicationId, data) => instance.put(`/adoption/${applicationId}/update`, data),
  getApplicationProgress: (applicationId) => instance.get(`/adoption/${applicationId}/progress`)
}

const admin = {
  getDashboard: () => instance.get('/admin/dashboard'),
  getUsers: (params = {}) => instance.get('/admin/users', { params }),
  getUserDetail: (userId) => instance.get(`/admin/users/${userId}`),
  toggleUserStatus: (userId) => instance.post(`/admin/users/${userId}/toggle-status`),
  getVerifications: (params = {}) => instance.get('/admin/verifications', { params }),
  reviewVerification: (profileId, action, remark = '') => instance.post(
    `/admin/verifications/${profileId}/review`,
    { action, remark }
  ),
  getPets: (params = {}) => instance.get('/admin/pets', { params }),
  createPet: (data) => instance.post('/admin/pets', data),
  updatePet: (petId, data) => instance.put(`/admin/pets/${petId}`, data),
  addPetImage: (petId, data) => instance.post(`/admin/pets/${petId}/images`, data),
  getApplications: (params = {}) => instance.get('/admin/applications', { params }),
  reviewApplication: (applicationId, status, comment = '') => instance.post(
    `/admin/applications/${applicationId}/review`,
    { status, comment }
  ),
  getCategories: () => instance.get('/pets/categories'),
  createCategory: (data) => instance.post('/admin/categories', data),
  getLogs: (params = {}) => instance.get('/admin/logs', { params }),
  getAdoptionReport: (period = 'month', year, month) => instance.get('/admin/reports/adoptions', {
    params: { period, year, month }
  }),
  getDonationReport: (year) => instance.get('/admin/reports/donations', { params: { year } })
}

const community = {
  getPosts: (params = {}) => instance.get('/community/posts', { params }),
  getPostDetail: (postId) => instance.get(`/community/posts/${postId}`),
  createPost: (data) => instance.post('/community/posts', data),
  updatePost: (postId, data) => instance.put(`/community/posts/${postId}`, data),
  deletePost: (postId) => instance.delete(`/community/posts/${postId}`),
  likePost: (postId) => instance.post(`/community/posts/${postId}/like`),
  createComment: (postId, data) => instance.post(`/community/posts/${postId}/comments`, data),
  likeComment: (commentId) => instance.post(`/community/comments/${commentId}/like`),
  deleteComment: (commentId) => instance.delete(`/community/comments/${commentId}`),
  getMyPosts: (params = {}) => instance.get('/community/my-posts', { params }),
  getPopularTags: () => instance.get('/community/tags')
}

const donation = {
  createDonation: (data) => instance.post('/donation', data),
  processPayment: (donationId, paymentMethod) => instance.post(
    `/donation/${donationId}/pay`,
    { payment_method: paymentMethod }
  ),
  getMyDonations: (params = {}) => instance.get('/donation/my-donations', { params }),
  getPublicDonations: (params = {}) => instance.get('/donation/public', { params }),
  getCampaigns: (lang = 'zh') => instance.get('/donation/campaigns', { params: { lang } }),
  getStats: () => instance.get('/donation/stats')
}

const notification = {
  getNotifications: (params = {}) => instance.get('/notification', { params }),
  getNotificationDetail: (notificationId) => instance.get(`/notification/${notificationId}`),
  markAsRead: (notificationId) => instance.post(`/notification/${notificationId}/read`),
  markAllAsRead: () => instance.post('/notification/read-all'),
  deleteNotification: (notificationId) => instance.delete(`/notification/${notificationId}`),
  getUnreadCount: () => instance.get('/notification/unread-count'),
  getTypes: (lang = 'zh') => instance.get('/notification/types', { params: { lang } })
}

const activities = {
  getActivities: () => Promise.resolve({
    activities: []
  })
}

export default {
  ...instance,
  auth,
  pets,
  adoption,
  admin,
  community,
  donation,
  notification,
  activities
}
