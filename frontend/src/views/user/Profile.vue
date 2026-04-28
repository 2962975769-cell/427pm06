<template>
  <div class="profile-page">
    <AppHeader />

    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">个人中心</h1>
        <p class="page-subtitle">管理您的账户信息和偏好设置</p>
      </div>
    </div>

    <div class="content-section">
      <div class="content-container">
        <div class="profile-layout">
          <div class="sidebar">
            <div class="user-card">
              <el-avatar :size="80" class="user-avatar">
                <img :src="userStore.profile?.avatar || defaultAvatar" alt="头像" />
              </el-avatar>
              <h3 class="username">{{ userStore.user?.username }}</h3>
              <div class="user-tags">
                <el-tag v-if="userStore.isAdmin" type="danger">管理员</el-tag>
                <el-tag v-else-if="userStore.isVerified" type="success">已认证</el-tag>
                <el-tag v-else type="warning">未认证</el-tag>
              </div>
            </div>

            <el-menu
              :default-active="activeMenu"
              @select="handleMenuSelect"
              class="profile-menu"
            >
              <el-menu-item index="info">
                <el-icon><User /></el-icon>
                <span>基本信息</span>
              </el-menu-item>
              <el-menu-item index="verification">
                <el-icon><DocumentChecked /></el-icon>
                <span>实名认证</span>
              </el-menu-item>
              <el-menu-item index="applications">
                <el-icon><Document /></el-icon>
                <span>我的申请</span>
              </el-menu-item>
              <el-menu-item index="posts">
                <el-icon><ChatDotRound /></el-icon>
                <span>我的帖子</span>
              </el-menu-item>
              <el-menu-item index="donations">
                <el-icon><Money /></el-icon>
                <span>我的捐赠</span>
              </el-menu-item>
              <el-menu-item index="notifications">
                <el-icon><Bell /></el-icon>
                <span>消息中心</span>
              </el-menu-item>
              <el-menu-item index="password">
                <el-icon><Lock /></el-icon>
                <span>修改密码</span>
              </el-menu-item>
              <el-menu-item v-if="userStore.isAdmin" index="admin">
                <el-icon><Setting /></el-icon>
                <span>管理后台</span>
              </el-menu-item>
            </el-menu>
          </div>

          <div class="main-content">
            <div v-show="activeMenu === 'info'" class="content-panel">
              <h2 class="panel-title">基本信息</h2>
              <el-form
                ref="infoFormRef"
                :model="infoForm"
                :rules="infoRules"
                label-width="100px"
                class="info-form"
              >
                <el-form-item label="用户名" prop="username">
                  <el-input v-model="infoForm.username" placeholder="请输入用户名" />
                </el-form-item>
                <el-form-item label="邮箱" prop="email">
                  <el-input v-model="infoForm.email" placeholder="请输入邮箱" />
                </el-form-item>
                <el-form-item label="手机号" prop="phone">
                  <el-input v-model="infoForm.phone" placeholder="请输入手机号" />
                </el-form-item>
                <el-form-item label="个人简介">
                  <el-input
                    v-model="infoForm.bio"
                    type="textarea"
                    :rows="3"
                    placeholder="介绍一下自己吧..."
                  />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="saving" @click="saveInfo">
                    保存修改
                  </el-button>
                </el-form-item>
              </el-form>
            </div>

            <div v-show="activeMenu === 'verification'" class="content-panel">
              <h2 class="panel-title">实名认证</h2>
              
              <el-alert
                v-if="userStore.profile?.verification_status === 'approved'"
                title="您的实名认证已通过"
                type="success"
                :closable="false"
                class="status-alert"
              >
                <template #icon>
                  <el-icon><CircleCheck /></el-icon>
                </template>
              </el-alert>

              <el-alert
                v-else-if="userStore.profile?.verification_status === 'pending'"
                title="您的实名认证正在审核中，请耐心等待"
                type="warning"
                :closable="false"
                class="status-alert"
              >
                <template #icon>
                  <el-icon><Clock /></el-icon>
                </template>
              </el-alert>

              <el-alert
                v-else-if="userStore.profile?.verification_status === 'rejected'"
                :title="`认证被拒绝: ${userStore.profile?.verification_remark || ''}`"
                type="error"
                :closable="false"
                class="status-alert"
              >
                <template #icon>
                  <el-icon><CircleClose /></el-icon>
                </template>
              </el-alert>

              <el-form
                ref="verificationFormRef"
                :model="verificationForm"
                :rules="verificationRules"
                label-width="120px"
                class="verification-form"
                v-if="userStore.profile?.verification_status !== 'approved'"
              >
                <el-form-item label="真实姓名" prop="real_name">
                  <el-input v-model="verificationForm.real_name" placeholder="请输入真实姓名" />
                </el-form-item>
                <el-form-item label="身份证号" prop="id_card_number">
                  <el-input v-model="verificationForm.id_card_number" placeholder="请输入身份证号" maxlength="18" />
                </el-form-item>
                <el-form-item label="身份证正面">
                  <el-upload
                    class="uploader"
                    :auto-upload="false"
                    :on-change="(file) => handleFileUpload(file, 'front')"
                    accept="image/*"
                  >
                    <div v-if="verificationForm.id_card_front" class="upload-preview">
                      <img :src="verificationForm.id_card_front" alt="身份证正面" />
                    </div>
                    <div v-else class="upload-placeholder">
                      <el-icon class="upload-icon"><Plus /></el-icon>
                      <span>点击上传身份证正面</span>
                    </div>
                  </el-upload>
                </el-form-item>
                <el-form-item label="身份证反面">
                  <el-upload
                    class="uploader"
                    :auto-upload="false"
                    :on-change="(file) => handleFileUpload(file, 'back')"
                    accept="image/*"
                  >
                    <div v-if="verificationForm.id_card_back" class="upload-preview">
                      <img :src="verificationForm.id_card_back" alt="身份证反面" />
                    </div>
                    <div v-else class="upload-placeholder">
                      <el-icon class="upload-icon"><Plus /></el-icon>
                      <span>点击上传身份证反面</span>
                    </div>
                  </el-upload>
                </el-form-item>
                <el-form-item label="居住地址">
                  <el-input v-model="verificationForm.address" placeholder="请输入详细居住地址" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="submitting" @click="submitVerification">
                    提交认证
                  </el-button>
                </el-form-item>
              </el-form>
            </div>

            <div v-show="activeMenu === 'password'" class="content-panel">
              <h2 class="panel-title">修改密码</h2>
              <el-form
                ref="passwordFormRef"
                :model="passwordForm"
                :rules="passwordRules"
                label-width="120px"
                class="password-form"
              >
                <el-form-item label="原密码" prop="old_password">
                  <el-input
                    v-model="passwordForm.old_password"
                    type="password"
                    placeholder="请输入原密码"
                    show-password
                  />
                </el-form-item>
                <el-form-item label="新密码" prop="new_password">
                  <el-input
                    v-model="passwordForm.new_password"
                    type="password"
                    placeholder="请输入新密码（至少8位，包含大小写字母和数字）"
                    show-password
                  />
                </el-form-item>
                <el-form-item label="确认新密码" prop="confirm_password">
                  <el-input
                    v-model="passwordForm.confirm_password"
                    type="password"
                    placeholder="请再次输入新密码"
                    show-password
                  />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="changingPassword" @click="changePassword">
                    修改密码
                  </el-button>
                </el-form-item>
              </el-form>
            </div>

            <div v-show="activeMenu === 'applications'" class="content-panel">
              <h2 class="panel-title">我的申请</h2>
              <el-empty v-if="applications.length === 0" description="暂无领养申请" />
              <div v-else class="applications-list">
                <div
                  v-for="app in applications"
                  :key="app.id"
                  class="application-item"
                  @click="viewApplication(app.id)"
                >
                  <div class="app-pet">
                    <img
                      :src="app.pet?.primary_image?.image_url || defaultPetImage"
                      :alt="app.pet?.name"
                    />
                    <div class="pet-info">
                      <h4>{{ app.pet?.name }}</h4>
                      <span class="pet-breed">{{ app.pet?.breed || '未知品种' }}</span>
                    </div>
                  </div>
                  <div class="app-status">
                    <el-tag :type="getStatusType(app.status)" size="large">
                      {{ getStatusText(app.status) }}
                    </el-tag>
                  </div>
                  <div class="app-date">
                    <span class="label">申请时间</span>
                    <span class="value">{{ formatDate(app.created_at) }}</span>
                  </div>
                </div>
              </div>
            </div>

            <div v-show="activeMenu === 'donations'" class="content-panel">
              <h2 class="panel-title">我的捐赠</h2>
              <el-empty v-if="donations.length === 0" description="暂无捐赠记录" />
              <div v-else class="donations-list">
                <div v-for="donation in donations" :key="donation.id" class="donation-item">
                  <div class="donation-icon">
                    <el-icon><Money /></el-icon>
                  </div>
                  <div class="donation-info">
                    <span class="donation-amount">¥{{ donation.amount || donation.item_value }}</span>
                    <span class="donation-type">{{ donation.donation_type === 'money' ? '金钱捐赠' : '物品捐赠' }}</span>
                  </div>
                  <div class="donation-date">
                    <span>{{ formatDate(donation.created_at) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <AppFooter />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import api from '@/api'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'

const router = useRouter()
const userStore = useUserStore()

const infoFormRef = ref(null)
const verificationFormRef = ref(null)
const passwordFormRef = ref(null)

const activeMenu = ref('info')
const saving = ref(false)
const submitting = ref(false)
const changingPassword = ref(false)

const applications = ref([])
const donations = ref([])

const defaultAvatar = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=default%20user%20avatar%20icon%20simple%20circle&image_size=square'
const defaultPetImage = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20together%20friendly%20portrait&image_size=square_hd'

const infoForm = reactive({
  username: '',
  email: '',
  phone: '',
  bio: ''
})

const verificationForm = reactive({
  real_name: '',
  id_card_number: '',
  id_card_front: '',
  id_card_back: '',
  address: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const infoRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

const verificationRules = {
  real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
  id_card_number: [
    { required: true, message: '请输入身份证号', trigger: 'blur' },
    { min: 18, max: 18, message: '身份证号必须为18位', trigger: 'blur' }
  ]
}

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.new_password) {
    callback(new Error('两次密码输入不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 8, message: '密码长度不能少于8位', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const handleMenuSelect = (index) => {
  activeMenu.value = index
  
  if (index === 'admin') {
    router.push('/admin')
  } else if (index === 'notifications') {
    router.push('/notifications')
  } else if (index === 'posts') {
    router.push('/community')
  }
}

const saveInfo = async () => {
  if (!infoFormRef.value) return
  
  await infoFormRef.value.validate(async (valid) => {
    if (valid) {
      saving.value = true
      try {
        await userStore.updateProfile(infoForm)
        ElMessage.success('保存成功')
      } catch (error) {
        console.error('Failed to save info:', error)
      } finally {
        saving.value = false
      }
    }
  })
}

const handleFileUpload = (file, type) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    if (type === 'front') {
      verificationForm.id_card_front = e.target.result
    } else {
      verificationForm.id_card_back = e.target.result
    }
  }
  reader.readAsDataURL(file.raw)
}

const submitVerification = async () => {
  if (!verificationFormRef.value) return
  
  await verificationFormRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        await userStore.submitVerification(verificationForm)
        ElMessage.success('认证申请已提交，请等待审核')
      } catch (error) {
        console.error('Failed to submit verification:', error)
      } finally {
        submitting.value = false
      }
    }
  })
}

const changePassword = async () => {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      changingPassword.value = true
      try {
        await api.auth.changePassword(passwordForm.old_password, passwordForm.new_password)
        ElMessage.success('密码修改成功')
        passwordForm.old_password = ''
        passwordForm.new_password = ''
        passwordForm.confirm_password = ''
      } catch (error) {
        console.error('Failed to change password:', error)
      } finally {
        changingPassword.value = false
      }
    }
  })
}

const fetchApplications = async () => {
  try {
    const response = await api.adoption.getMyApplications()
    applications.value = response.applications
  } catch (error) {
    console.error('Failed to fetch applications:', error)
  }
}

const fetchDonations = async () => {
  try {
    const response = await api.donation.getMyDonations()
    donations.value = response.donations
  } catch (error) {
    console.error('Failed to fetch donations:', error)
  }
}

const viewApplication = (id) => {
  router.push(`/adoption/application/${id}`)
}

const getStatusType = (status) => {
  const typeMap = {
    'pending': 'warning',
    'under_review': 'primary',
    'approved': 'success',
    'rejected': 'danger',
    'completed': 'success',
    'cancelled': 'info'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    'pending': '待审核',
    'under_review': '审核中',
    'approved': '已通过',
    'rejected': '已拒绝',
    'completed': '已完成',
    'cancelled': '已取消'
  }
  return textMap[status] || status
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

watch(
  () => userStore.user,
  (user) => {
    if (user) {
      infoForm.username = user.username || ''
      infoForm.email = user.email || ''
      infoForm.phone = user.phone || ''
    }
  },
  { immediate: true }
)

watch(
  () => userStore.profile,
  (profile) => {
    if (profile) {
      infoForm.bio = profile.bio || ''
      verificationForm.real_name = profile.real_name || ''
      verificationForm.id_card_number = profile.id_card_number || ''
      verificationForm.address = profile.address || ''
    }
  },
  { immediate: true }
)

onMounted(() => {
  fetchApplications()
  fetchDonations()
})
</script>

<style lang="scss" scoped>
.profile-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.page-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 100px 20px 60px;
  text-align: center;
}

.header-content {
  max-width: 800px;
  margin: 0 auto;
}

.page-title {
  font-size: 36px;
  font-weight: 700;
  color: white;
  margin-bottom: 12px;
}

.page-subtitle {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
  margin: 0;
}

.content-section {
  padding: 40px 20px;
}

.content-container {
  max-width: 1200px;
  margin: 0 auto;
}

.profile-layout {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 40px;
}

.sidebar {
  .user-card {
    background: white;
    border-radius: 16px;
    padding: 32px 24px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
    margin-bottom: 24px;
  }

  .user-avatar {
    margin-bottom: 16px;
    border: 4px solid #f0f2f5;
  }

  .username {
    font-size: 20px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 12px;
  }

  .user-tags {
    display: flex;
    justify-content: center;
    gap: 8px;
  }

  .profile-menu {
    background: white;
    border-radius: 16px;
    border: none;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);

    :deep(.el-menu-item) {
      height: 50px;
      line-height: 50px;
      margin: 0 4px;
      border-radius: 8px;

      &.is-active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;

        .el-icon {
          color: white;
        }
      }
    }
  }
}

.main-content {
  .content-panel {
    background: white;
    border-radius: 16px;
    padding: 32px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  }

  .panel-title {
    font-size: 20px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 24px;
    padding-bottom: 16px;
    border-bottom: 1px solid #f0f2f5;
  }

  .info-form,
  .verification-form,
  .password-form {
    max-width: 500px;
  }

  .status-alert {
    margin-bottom: 24px;
    border-radius: 12px;
  }
}

.uploader {
  :deep(.el-upload) {
    width: 100%;
  }

  .upload-preview {
    width: 100%;
    height: 160px;
    border: 2px dashed #dcdfe6;
    border-radius: 12px;
    overflow: hidden;

    img {
      width: 100%;
      height: 100%;
      object-fit: contain;
    }
  }

  .upload-placeholder {
    width: 100%;
    height: 160px;
    border: 2px dashed #dcdfe6;
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.3s ease;

    &:hover {
      border-color: #667eea;
    }

    .upload-icon {
      font-size: 36px;
      color: #c0c4cc;
      margin-bottom: 8px;
    }

    span {
      font-size: 14px;
      color: #909399;
    }
  }
}

.applications-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.application-item {
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    background: #e4e7ed;
  }

  .app-pet {
    display: flex;
    align-items: center;
    gap: 16px;
    flex: 1;

    img {
      width: 80px;
      height: 80px;
      border-radius: 12px;
      object-fit: cover;
    }

    .pet-info {
      h4 {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin: 0 0 4px;
      }

      .pet-breed {
        font-size: 13px;
        color: #909399;
      }
    }
  }

  .app-date {
    display: flex;
    flex-direction: column;
    gap: 4px;

    .label {
      font-size: 12px;
      color: #909399;
    }

    .value {
      font-size: 14px;
      color: #606266;
      font-weight: 500;
    }
  }
}

.donations-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.donation-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: #f5f7fa;
  border-radius: 12px;

  .donation-icon {
    width: 48px;
    height: 48px;
    background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;

    .el-icon {
      font-size: 24px;
      color: white;
    }
  }

  .donation-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;

    .donation-amount {
      font-size: 18px;
      font-weight: 700;
      color: #67c23a;
    }

    .donation-type {
      font-size: 13px;
      color: #909399;
    }
  }

  .donation-date {
    font-size: 14px;
    color: #909399;
  }
}

@media (max-width: 768px) {
  .profile-layout {
    grid-template-columns: 1fr;
  }

  .sidebar {
    .profile-menu {
      display: flex;
      overflow-x: auto;
      white-space: nowrap;

      :deep(.el-menu-item) {
        display: inline-flex;
        width: auto;
        padding: 0 16px;
      }
    }
  }

  .application-item {
    flex-wrap: wrap;
  }
}
</style>
