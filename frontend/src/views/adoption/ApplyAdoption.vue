<template>
  <div class="apply-page">
    <AppHeader />

    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">申请领养</h1>
        <p class="page-subtitle">请填写以下信息，我们会尽快审核您的申请</p>
      </div>
    </div>

    <div class="content-section" v-loading="loading">
      <div class="content-container">
        <div v-if="pet" class="pet-info-card">
          <div class="pet-preview">
            <img
              :src="pet.primary_image?.image_url || defaultPetImage"
              :alt="pet.name"
            />
          </div>
          <div class="pet-details">
            <h2>{{ pet.name }}</h2>
            <div class="pet-meta">
              <span><el-icon><Promotion /></el-icon> {{ pet.breed || '未知品种' }}</span>
              <span><el-icon><Timer /></el-icon> {{ pet.age || '未知年龄' }}</span>
              <span><el-icon><Male v-if="pet.gender === '公'" /><Female v-else-if="pet.gender === '母'" /><Question v-else /></el-icon> {{ pet.gender || '未知' }}</span>
            </div>
          </div>
        </div>

        <el-card class="form-card">
          <template #header>
            <div class="card-header">
              <el-icon><DocumentAdd /></el-icon>
              <span>领养申请表单</span>
            </div>
          </template>

          <el-alert
            title="请确保您已完成实名认证"
            type="warning"
            :closable="false"
            class="verify-alert"
            v-if="!userStore.isVerified"
          >
            <template #default>
              领养申请前需要先完成实名认证。
              <el-button type="text" @click="goToVerification">去认证</el-button>
            </template>
          </el-alert>

          <el-steps :active="currentStep" align-center class="form-steps">
            <el-step title="基本信息" />
            <el-step title="居住环境" />
            <el-step title="养宠经验" />
            <el-step title="确认提交" />
          </el-steps>

          <el-form
            ref="formRef"
            :model="formData"
            :rules="formRules"
            label-width="140px"
            class="application-form"
            v-if="userStore.isVerified"
          >
            <div v-show="currentStep === 0" class="step-content">
              <el-form-item label="领养原因" prop="reason">
                <el-input
                  v-model="formData.reason"
                  type="textarea"
                  :rows="4"
                  placeholder="请详细说明您想要领养这只宠物的原因..."
                />
              </el-form-item>

              <el-form-item label="紧急联系人" prop="emergency_contact">
                <el-input v-model="formData.emergency_contact" placeholder="请输入紧急联系人姓名" />
              </el-form-item>

              <el-form-item label="紧急联系电话" prop="emergency_phone">
                <el-input v-model="formData.emergency_phone" placeholder="请输入紧急联系电话" />
              </el-form-item>
            </div>

            <div v-show="currentStep === 1" class="step-content">
              <el-form-item label="居住情况" prop="living_situation">
                <el-select v-model="formData.living_situation" placeholder="请选择您的居住情况" style="width: 100%">
                  <el-option label="自有住房" value="own_house" />
                  <el-option label="租房" value="rental" />
                  <el-option label="公寓" value="apartment" />
                  <el-option label="别墅" value="villa" />
                </el-select>
              </el-form-item>

              <el-form-item label="是否有围栏院子" prop="has_fenced_yard">
                <el-radio-group v-model="formData.has_fenced_yard">
                  <el-radio :value="true">是</el-radio>
                  <el-radio :value="false">否</el-radio>
                </el-radio-group>
              </el-form-item>

              <el-form-item label="工作时间安排" prop="work_schedule">
                <el-select v-model="formData.work_schedule" placeholder="请选择您的工作时间安排" style="width: 100%">
                  <el-option label="朝九晚五" value="9_5" />
                  <el-option label="弹性工作时间" value="flexible" />
                  <el-option label="需要经常出差" value="travel" />
                  <el-option label="居家办公" value="remote" />
                </el-select>
              </el-form-item>
            </div>

            <div v-show="currentStep === 2" class="step-content">
              <el-form-item label="是否有养宠经验" prop="has_pet_experience">
                <el-radio-group v-model="formData.has_pet_experience">
                  <el-radio :value="true">是</el-radio>
                  <el-radio :value="false">否</el-radio>
                </el-radio-group>
              </el-form-item>

              <el-form-item label="养宠经验详情" prop="pet_experience_details" v-if="formData.has_pet_experience">
                <el-input
                  v-model="formData.pet_experience_details"
                  type="textarea"
                  :rows="4"
                  placeholder="请详细描述您的养宠经验..."
                />
              </el-form-item>

              <el-form-item label="每月养宠预算(元)" prop="monthly_budget">
                <el-input-number
                  v-model="formData.monthly_budget"
                  :min="0"
                  :max="10000"
                  placeholder="请输入每月养宠预算"
                  style="width: 200px"
                />
              </el-form-item>

              <el-form-item label="推荐人姓名" prop="reference_name">
                <el-input v-model="formData.reference_name" placeholder="如有推荐人请填写" />
              </el-form-item>

              <el-form-item label="推荐人电话" prop="reference_phone">
                <el-input v-model="formData.reference_phone" placeholder="推荐人联系电话" />
              </el-form-item>
            </div>

            <div v-show="currentStep === 3" class="step-content confirm-section">
              <h3 class="confirm-title">请确认您的申请信息</h3>
              
              <div class="confirm-items">
                <div class="confirm-item">
                  <span class="confirm-label">领养原因：</span>
                  <span class="confirm-value">{{ formData.reason || '-' }}</span>
                </div>
                <div class="confirm-item">
                  <span class="confirm-label">居住情况：</span>
                  <span class="confirm-value">{{ getLivingSituationText(formData.living_situation) }}</span>
                </div>
                <div class="confirm-item">
                  <span class="confirm-label">有围栏院子：</span>
                  <span class="confirm-value">{{ formData.has_fenced_yard ? '是' : '否' }}</span>
                </div>
                <div class="confirm-item">
                  <span class="confirm-label">工作时间：</span>
                  <span class="confirm-value">{{ getWorkScheduleText(formData.work_schedule) }}</span>
                </div>
                <div class="confirm-item">
                  <span class="confirm-label">养宠经验：</span>
                  <span class="confirm-value">{{ formData.has_pet_experience ? '有' : '无' }}</span>
                </div>
                <div class="confirm-item" v-if="formData.monthly_budget">
                  <span class="confirm-label">每月预算：</span>
                  <span class="confirm-value">¥{{ formData.monthly_budget }}</span>
                </div>
                <div class="confirm-item">
                  <span class="confirm-label">紧急联系人：</span>
                  <span class="confirm-value">{{ formData.emergency_contact || '-' }}</span>
                </div>
                <div class="confirm-item">
                  <span class="confirm-label">紧急电话：</span>
                  <span class="confirm-value">{{ formData.emergency_phone || '-' }}</span>
                </div>
              </div>

              <el-checkbox v-model="agreed" class="agreement-checkbox">
                我已阅读并同意
                <a href="#" class="agreement-link">《领养协议》</a>
                和
                <a href="#" class="agreement-link">《责任须知》</a>
              </el-checkbox>
            </div>

            <div class="form-actions">
              <el-button
                v-if="currentStep > 0"
                size="large"
                @click="prevStep"
              >
                上一步
              </el-button>
              <el-button
                v-if="currentStep < 3"
                type="primary"
                size="large"
                @click="nextStep"
              >
                下一步
              </el-button>
              <el-button
                v-if="currentStep === 3"
                type="primary"
                size="large"
                :loading="submitting"
                :disabled="!agreed"
                @click="submitApplication"
              >
                提交申请
              </el-button>
            </div>
          </el-form>
        </el-card>
      </div>
    </div>

    <AppFooter />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import api from '@/api'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)
const submitting = ref(false)
const currentStep = ref(0)
const pet = ref(null)
const agreed = ref(false)

const defaultPetImage = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20together%20friendly%20portrait&image_size=square_hd'

const formData = reactive({
  reason: '',
  living_situation: '',
  has_fenced_yard: false,
  work_schedule: '',
  has_pet_experience: false,
  pet_experience_details: '',
  monthly_budget: null,
  emergency_contact: '',
  emergency_phone: '',
  reference_name: '',
  reference_phone: ''
})

const formRules = {
  reason: [{ required: true, message: '请填写领养原因', trigger: 'blur' }],
  living_situation: [{ required: true, message: '请选择居住情况', trigger: 'change' }],
  work_schedule: [{ required: true, message: '请选择工作时间安排', trigger: 'change' }],
  emergency_contact: [{ required: true, message: '请填写紧急联系人', trigger: 'blur' }],
  emergency_phone: [{ required: true, message: '请填写紧急联系电话', trigger: 'blur' }]
}

const fetchPet = async () => {
  const petId = route.params.petId
  if (!petId) return

  loading.value = true
  try {
    const response = await api.pets.getPetDetail(petId)
    pet.value = response.pet
  } catch (error) {
    console.error('Failed to fetch pet:', error)
    ElMessage.error('获取宠物信息失败')
  } finally {
    loading.value = false
  }
}

const getLivingSituationText = (value) => {
  const map = {
    'own_house': '自有住房',
    'rental': '租房',
    'apartment': '公寓',
    'villa': '别墅'
  }
  return map[value] || '-'
}

const getWorkScheduleText = (value) => {
  const map = {
    '9_5': '朝九晚五',
    'flexible': '弹性工作时间',
    'travel': '需要经常出差',
    'remote': '居家办公'
  }
  return map[value] || '-'
}

const nextStep = async () => {
  if (!formRef.value) {
    console.error('Form ref is not available')
    return
  }

  let valid = true
  
  if (currentStep.value === 0) {
    await formRef.value.validateField('reason', (error) => {
      if (error) valid = false
    })
    await formRef.value.validateField('emergency_contact', (error) => {
      if (error) valid = false
    })
    await formRef.value.validateField('emergency_phone', (error) => {
      if (error) valid = false
    })
  } else if (currentStep.value === 1) {
    await formRef.value.validateField('living_situation', (error) => {
      if (error) valid = false
    })
    await formRef.value.validateField('work_schedule', (error) => {
      if (error) valid = false
    })
  }
  
  if (valid) {
    currentStep.value++
  }
}

const prevStep = () => {
  if (currentStep.value > 0) {
    currentStep.value--
  }
}

const submitApplication = async () => {
  if (!agreed.value) {
    ElMessage.warning('请先阅读并同意领养协议')
    return
  }

  submitting.value = true
  try {
    const petId = route.params.petId
    const response = await api.adoption.submitApplication({
      pet_id: parseInt(petId),
      ...formData
    })
    
    ElMessage.success('申请提交成功！')
    router.push('/adoption/my-applications')
  } catch (error) {
    console.error('Failed to submit application:', error)
  } finally {
    submitting.value = false
  }
}

const goToVerification = () => {
  router.push('/profile/verification')
}

onMounted(() => {
  fetchPet()
})
</script>

<style lang="scss" scoped>
.apply-page {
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
  max-width: 900px;
  margin: 0 auto;
}

.pet-info-card {
  display: flex;
  gap: 24px;
  background: white;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.pet-preview {
  width: 120px;
  height: 120px;
  flex-shrink: 0;
  border-radius: 12px;
  overflow: hidden;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.pet-details {
  flex: 1;

  h2 {
    font-size: 24px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 12px;
  }
}

.pet-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;

  span {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 14px;
    color: #909399;

    .el-icon {
      font-size: 16px;
    }
  }
}

.form-card {
  border-radius: 16px;
  border: none;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);

  :deep(.el-card__header) {
    border-bottom: 1px solid #f0f2f5;
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 600;
  color: #303133;

  .el-icon {
    font-size: 20px;
    color: #667eea;
  }
}

.verify-alert {
  margin-bottom: 24px;
}

.form-steps {
  margin: 32px 0;
  padding: 0 40px;
}

.step-content {
  padding: 0 40px;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateX(20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.application-form {
  :deep(.el-form-item) {
    margin-bottom: 24px;
  }
}

.confirm-section {
  .confirm-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 24px;
    padding-bottom: 16px;
    border-bottom: 1px solid #f0f2f5;
  }

  .confirm-items {
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-bottom: 24px;
  }

  .confirm-item {
    display: flex;
    gap: 8px;

    .confirm-label {
      font-size: 14px;
      color: #909399;
      min-width: 120px;
    }

    .confirm-value {
      font-size: 14px;
      color: #303133;
      font-weight: 500;
    }
  }
}

.agreement-checkbox {
  :deep(.el-checkbox__label) {
    font-size: 14px;
    color: #606266;
  }

  .agreement-link {
    color: #667eea;
    text-decoration: none;

    &:hover {
      text-decoration: underline;
    }
  }
}

.form-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 40px;
  padding-top: 24px;
  border-top: 1px solid #f0f2f5;
}

@media (max-width: 768px) {
  .pet-info-card {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .form-steps {
    padding: 0;
  }

  .step-content {
    padding: 0;
  }

  .confirm-section {
    .confirm-item {
      flex-direction: column;
      gap: 4px;
    }
  }
}
</style>
