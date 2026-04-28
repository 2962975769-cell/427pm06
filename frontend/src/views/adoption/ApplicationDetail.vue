<template>
  <div class="application-detail-page">
    <AppHeader />

    <div class="page-header">
      <div class="header-content">
        <el-button text type="primary" @click="goBack" class="back-btn">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h1 class="page-title">申请详情</h1>
      </div>
    </div>

    <div class="content-section">
      <div class="content-container" v-loading="loading">
        <div class="application-card" v-if="application">
          <div class="pet-section">
            <img
              :src="application.pet?.primary_image?.image_url || defaultPetImage"
              :alt="application.pet?.name"
              class="pet-image"
            />
            <div class="pet-info">
              <h2 class="pet-name">{{ application.pet?.name || '未知宠物' }}</h2>
              <p class="pet-breed">{{ application.pet?.breed || '未知品种' }}</p>
              <el-tag :type="getStatusType(application.status)" size="large">
                {{ getStatusText(application.status) }}
              </el-tag>
            </div>
          </div>

          <el-divider />

          <div class="info-sections">
            <div class="info-section">
              <h3 class="section-title">申请信息</h3>
              <el-descriptions :column="2" border>
                <el-descriptions-item label="申请时间">
                  {{ formatDate(application.created_at) }}
                </el-descriptions-item>
                <el-descriptions-item label="申请编号">
                  #{{ application.id }}
                </el-descriptions-item>
                <el-descriptions-item label="领养原因">
                  {{ application.reason }}
                </el-descriptions-item>
                <el-descriptions-item label="居住情况">
                  {{ getLivingSituationText(application.living_situation) }}
                </el-descriptions-item>
                <el-descriptions-item label="工作时间">
                  {{ getWorkScheduleText(application.work_schedule) }}
                </el-descriptions-item>
                <el-descriptions-item label="月预算">
                  {{ application.monthly_budget ? `¥${application.monthly_budget}` : '-' }}
                </el-descriptions-item>
                <el-descriptions-item label="是否有养宠经验">
                  {{ application.has_pet_experience ? '是' : '否' }}
                </el-descriptions-item>
                <el-descriptions-item label="是否有围栏庭院">
                  {{ application.has_fenced_yard ? '是' : '否' }}
                </el-descriptions-item>
                <el-descriptions-item label="紧急联系人">
                  {{ application.emergency_contact }}
                </el-descriptions-item>
                <el-descriptions-item label="紧急联系电话">
                  {{ application.emergency_phone }}
                </el-descriptions-item>
              </el-descriptions>
            </div>

            <div class="info-section" v-if="application.admin_comment">
              <h3 class="section-title">审核备注</h3>
              <el-alert :title="application.admin_comment" type="info" show-icon />
            </div>

            <div class="info-section">
              <h3 class="section-title">申请进度</h3>
              <el-timeline>
                <el-timeline-item
                  v-for="(status, index) in statusHistory"
                  :key="index"
                  :timestamp="formatDate(status.created_at)"
                  placement="top"
                >
                  <el-card>
                    <h4>{{ getStatusText(status.status) }}</h4>
                    <p v-if="status.comment">{{ status.comment }}</p>
                  </el-card>
                </el-timeline-item>
              </el-timeline>
            </div>
          </div>

          <div class="action-buttons" v-if="application.status === 'pending'">
            <el-button type="danger" @click="cancelApplication">
              取消申请
            </el-button>
          </div>
        </div>

        <el-empty v-else description="申请不存在" />
      </div>
    </div>

    <AppFooter />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import api from '@/api'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'

const router = useRouter()
const route = useRoute()

const loading = ref(false)
const application = ref(null)
const statusHistory = ref([])

const defaultPetImage = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20together%20friendly%20portrait&image_size=square_hd'

const getStatusType = (status) => {
  const typeMap = {
    'pending': 'warning',
    'under_review': 'primary',
    'interview_scheduled': 'info',
    'interview_completed': 'info',
    'approved': 'success',
    'rejected': 'danger',
    'contract_signed': 'success',
    'completed': 'success',
    'cancelled': 'info'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    'pending': '待审核',
    'under_review': '审核中',
    'interview_scheduled': '预约家访',
    'interview_completed': '家访完成',
    'approved': '已通过',
    'rejected': '已拒绝',
    'contract_signed': '签订协议',
    'completed': '已完成',
    'cancelled': '已取消'
  }
  return textMap[status] || status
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

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const fetchApplication = async () => {
  const applicationId = route.params.id
  if (!applicationId) {
    ElMessage.error('无效的申请ID')
    return
  }

  loading.value = true
  try {
    const response = await api.adoption.getApplicationDetail(applicationId)
    application.value = response.application
    statusHistory.value = response.status_history || []
  } catch (error) {
    console.error('Failed to fetch application:', error)
    ElMessage.error('获取申请详情失败')
  } finally {
    loading.value = false
  }
}

const cancelApplication = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要取消这个领养申请吗？此操作不可撤销。',
      '取消申请',
      {
        confirmButtonText: '确定取消',
        cancelButtonText: '暂不取消',
        type: 'warning'
      }
    )

    const applicationId = route.params.id
    await api.adoption.cancelApplication(applicationId)
    ElMessage.success('申请已取消')
    fetchApplication()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to cancel application:', error)
    }
  }
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  fetchApplication()
})
</script>

<style lang="scss" scoped>
.application-detail-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.page-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 100px 20px 60px;
}

.header-content {
  max-width: 800px;
  margin: 0 auto;
  position: relative;

  .back-btn {
    position: absolute;
    left: 0;
    top: 0;
    color: white;

    &:hover {
      color: rgba(255, 255, 255, 0.8);
    }
  }
}

.page-title {
  font-size: 36px;
  font-weight: 700;
  color: white;
  margin: 0;
  text-align: center;
}

.content-section {
  padding: 40px 20px;
}

.content-container {
  max-width: 900px;
  margin: 0 auto;
}

.application-card {
  background: white;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.pet-section {
  display: flex;
  align-items: center;
  gap: 24px;

  .pet-image {
    width: 120px;
    height: 120px;
    border-radius: 16px;
    object-fit: cover;
  }

  .pet-info {
    display: flex;
    flex-direction: column;
    gap: 8px;

    .pet-name {
      font-size: 24px;
      font-weight: 600;
      color: #303133;
      margin: 0;
    }

    .pet-breed {
      font-size: 14px;
      color: #909399;
      margin: 0;
    }
  }
}

.info-sections {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.info-section {
  .section-title {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 16px;
  }
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #ebeef5;
}
</style>
