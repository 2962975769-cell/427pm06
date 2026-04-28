<template>
  <div class="my-applications-page">
    <AppHeader />

    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">我的申请</h1>
        <p class="page-subtitle">查看和跟踪您的领养申请进度</p>
      </div>
    </div>

    <div class="content-section">
      <div class="content-container">
        <div class="filter-bar">
          <el-select v-model="filterStatus" placeholder="全部状态" clearable @change="fetchApplications">
            <el-option label="待审核" value="pending" />
            <el-option label="审核中" value="under_review" />
            <el-option label="已通过" value="approved" />
            <el-option label="已拒绝" value="rejected" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </div>

        <div class="applications-list" v-loading="loading">
          <el-empty v-if="applications.length === 0" description="暂无领养申请" />
          
          <div
            v-for="app in applications"
            :key="app.id"
            class="application-card"
            @click="viewApplication(app.id)"
          >
            <div class="pet-info">
              <img
                :src="app.pet?.primary_image?.image_url || defaultPetImage"
                :alt="app.pet?.name"
              />
              <div class="pet-details">
                <h3 class="pet-name">{{ app.pet?.name || '未知宠物' }}</h3>
                <span class="pet-breed">{{ app.pet?.breed || '未知品种' }}</span>
              </div>
            </div>
            
            <div class="application-info">
              <el-tag :type="getStatusType(app.status)" size="large">
                {{ getStatusText(app.status) }}
              </el-tag>
              <span class="apply-date">申请时间: {{ formatDate(app.created_at) }}</span>
            </div>

            <div class="application-actions">
              <el-button text type="primary" @click.stop="viewApplication(app.id)">
                查看详情
                <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </div>
        </div>

        <div class="pagination-container" v-if="total > 0">
          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.perPage"
            :page-sizes="[10, 20, 50]"
            :total="total"
            layout="total, sizes, prev, pager, next"
            @size-change="fetchApplications"
            @current-change="fetchApplications"
          />
        </div>
      </div>
    </div>

    <AppFooter />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowRight } from '@element-plus/icons-vue'
import api from '@/api'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'

const router = useRouter()

const loading = ref(false)
const applications = ref([])
const filterStatus = ref('')
const total = ref(0)

const defaultPetImage = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20together%20friendly%20portrait&image_size=square_hd'

const pagination = reactive({
  page: 1,
  perPage: 10
})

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

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const fetchApplications = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      per_page: pagination.perPage
    }
    if (filterStatus.value) {
      params.status = filterStatus.value
    }
    
    const response = await api.adoption.getMyApplications(params)
    applications.value = response.applications
    total.value = response.total
  } catch (error) {
    console.error('Failed to fetch applications:', error)
    ElMessage.error('获取申请列表失败')
  } finally {
    loading.value = false
  }
}

const viewApplication = (id) => {
  router.push(`/adoption/application/${id}`)
}

onMounted(() => {
  fetchApplications()
})
</script>

<style lang="scss" scoped>
.my-applications-page {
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
  max-width: 1000px;
  margin: 0 auto;
}

.filter-bar {
  margin-bottom: 24px;
}

.applications-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.application-card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 20px;

  &:hover {
    transform: translateX(4px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
  }
}

.pet-info {
  display: flex;
  align-items: center;
  gap: 16px;

  img {
    width: 80px;
    height: 80px;
    border-radius: 12px;
    object-fit: cover;
  }
}

.pet-details {
  display: flex;
  flex-direction: column;
  gap: 4px;

  .pet-name {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
    margin: 0;
  }

  .pet-breed {
    font-size: 13px;
    color: #909399;
  }
}

.application-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;

  .apply-date {
    font-size: 13px;
    color: #909399;
  }
}

.application-actions {
  margin-left: auto;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 40px;
}
</style>
