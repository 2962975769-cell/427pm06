<template>
  <div class="pet-detail-page">
    <AppHeader />

    <div class="page-breadcrumb">
      <div class="breadcrumb-container">
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/pets' }">领养中心</el-breadcrumb-item>
          <el-breadcrumb-item>{{ pet?.name || '宠物详情' }}</el-breadcrumb-item>
        </el-breadcrumb>
      </div>
    </div>

    <div class="content-section" v-loading="loading">
      <div class="content-container">
        <div class="pet-detail-content" v-if="pet">
          <div class="pet-gallery-section">
            <div class="main-image">
              <el-carousel :interval="5000" arrow="always" height="500px">
                <el-carousel-item v-for="(image, index) in allImages" :key="index">
                  <img :src="image.image_url" :alt="image.caption || `图片 ${index + 1}`" />
                </el-carousel-item>
              </el-carousel>
            </div>
            <div class="thumbnail-list" v-if="allImages.length > 1">
              <div
                v-for="(image, index) in allImages"
                :key="index"
                class="thumbnail-item"
                :class="{ 'is-active': activeImageIndex === index }"
                @click="activeImageIndex = index"
              >
                <img :src="image.image_url" :alt="image.caption || `缩略图 ${index + 1}`" />
              </div>
            </div>
          </div>

          <div class="pet-info-section">
            <div class="pet-header">
              <h1 class="pet-name">
                {{ pet.name }}
                <el-tag v-if="pet.is_featured" type="warning" size="large">推荐</el-tag>
                <el-tag :type="statusType" size="large">{{ statusText }}</el-tag>
              </h1>
              <div class="pet-stats">
                <span class="stat">
                  <el-icon><View /></el-icon>
                  {{ pet.view_count || 0 }} 浏览
                </span>
                <span class="stat">
                  <el-icon><Heart /></el-icon>
                  {{ pet.like_count || 0 }} 喜欢
                </span>
              </div>
            </div>

            <div class="pet-basic-info">
              <div class="info-item">
                <span class="info-label">品种</span>
                <span class="info-value">{{ pet.breed || '未知' }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">年龄</span>
                <span class="info-value">{{ pet.age || '未知' }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">性别</span>
                <span class="info-value">
                  <el-icon><Male v-if="pet.gender === '公'" /><Female v-else-if="pet.gender === '母'" /><Question v-else /></el-icon>
                  {{ pet.gender || '未知' }}
                </span>
              </div>
              <div class="info-item" v-if="pet.weight">
                <span class="info-label">体重</span>
                <span class="info-value">{{ pet.weight }} kg</span>
              </div>
              <div class="info-item" v-if="pet.color">
                <span class="info-label">毛色</span>
                <span class="info-value">{{ pet.color }}</span>
              </div>
            </div>

            <div class="pet-location" v-if="pet.address">
              <div class="location-header">
                <el-icon><Location /></el-icon>
                <span class="location-label">所在位置</span>
              </div>
              <p class="location-address">{{ pet.address }}</p>
              <div v-if="pet.distance !== undefined" class="location-distance">
                距离您约 {{ formatDistance(pet.distance) }}
              </div>
            </div>

            <div class="pet-actions">
              <el-button
                type="primary"
                size="large"
                :disabled="pet.status !== 'available'"
                @click="handleApply"
                class="apply-btn"
              >
                <el-icon><DocumentAdd /></el-icon>
                申请领养
              </el-button>
              <el-button size="large" @click="handleLike">
                <el-icon><Heart /></el-icon>
                喜欢
              </el-button>
              <el-button size="large">
                <el-icon><Share /></el-icon>
                分享
              </el-button>
            </div>
          </div>
        </div>

        <el-tabs v-model="activeTab" class="detail-tabs">
          <el-tab-pane label="宠物简介" name="description">
            <div class="tab-content">
              <h3>关于 {{ pet?.name }}</h3>
              <p class="description-text">{{ pet?.description || '暂无描述' }}</p>
            </div>
          </el-tab-pane>

          <el-tab-pane label="领养要求" name="requirements">
            <div class="tab-content">
              <h3>领养要求</h3>
              <div v-if="pet?.adoption_requirements" class="requirements-content">
                <p>{{ pet.adoption_requirements }}</p>
              </div>
              <div v-else class="requirements-list">
                <div class="requirement-item">
                  <el-icon class="check-icon"><CircleCheck /></el-icon>
                  <span>有稳定的住所和收入</span>
                </div>
                <div class="requirement-item">
                  <el-icon class="check-icon"><CircleCheck /></el-icon>
                  <span>了解宠物的基本护理知识</span>
                </div>
                <div class="requirement-item">
                  <el-icon class="check-icon"><CircleCheck /></el-icon>
                  <span>愿意花费时间陪伴和训练</span>
                </div>
                <div class="requirement-item">
                  <el-icon class="check-icon"><CircleCheck /></el-icon>
                  <span>同意定期回访和签订领养协议</span>
                </div>
                <div class="requirement-item">
                  <el-icon class="check-icon"><CircleCheck /></el-icon>
                  <span>家庭成员同意养宠</span>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <el-tab-pane label="健康档案" name="health">
            <div class="tab-content">
              <h3>健康档案</h3>
              <div v-if="healthRecords.length > 0" class="health-records">
                <div v-for="record in healthRecords" :key="record.id" class="health-record-item">
                  <div class="record-header">
                    <el-tag :type="getRecordTypeTag(record.record_type)">{{ record.record_type }}</el-tag>
                    <span class="record-date">{{ formatDate(record.record_date) }}</span>
                  </div>
                  <h4 class="record-title">{{ record.title }}</h4>
                  <p v-if="record.description" class="record-desc">{{ record.description }}</p>
                  <div class="record-details">
                    <span v-if="record.veterinarian" class="detail-item">
                      <el-icon><User /></el-icon>
                      医生：{{ record.veterinarian }}
                    </span>
                    <span v-if="record.clinic" class="detail-item">
                      <el-icon><OfficeBuilding /></el-icon>
                      医院：{{ record.clinic }}
                    </span>
                    <span v-if="record.next_check_date" class="detail-item">
                      <el-icon><Timer /></el-icon>
                      下次检查：{{ formatDate(record.next_check_date) }}
                    </span>
                  </div>
                </div>
              </div>
              <el-empty v-else description="暂无健康档案记录" />
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>

    <AppFooter />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import api from '@/api'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loading = ref(false)
const pet = ref(null)
const healthRecords = ref([])
const activeImageIndex = ref(0)
const activeTab = ref('description')

const allImages = computed(() => {
  if (!pet.value) return []
  const images = pet.value.images || []
  return images.length > 0 ? images : [{ image_url: defaultPetImage }]
})

const defaultPetImage = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20together%20friendly%20portrait&image_size=square_hd'

const statusType = computed(() => {
  if (!pet.value) return 'info'
  switch (pet.value.status) {
    case 'available':
      return 'success'
    case 'pending':
    case 'under_review':
      return 'warning'
    case 'adopted':
      return 'info'
    default:
      return 'info'
  }
})

const statusText = computed(() => {
  if (!pet.value) return ''
  const statusMap = {
    'available': '待领养',
    'pending': '审核中',
    'under_review': '审核中',
    'adopted': '已领养',
    'reserved': '已预留'
  }
  return statusMap[pet.value.status] || pet.value.status
})

const fetchPetDetail = async () => {
  const petId = route.params.id
  if (!petId) return

  loading.value = true
  try {
    const response = await api.pets.getPetDetail(petId)
    pet.value = response.pet
    healthRecords.value = response.pet.health_records || []
  } catch (error) {
    console.error('Failed to fetch pet detail:', error)
    ElMessage.error('获取宠物信息失败')
  } finally {
    loading.value = false
  }
}

const handleApply = () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push({
      path: '/login',
      query: { redirect: `/pets/${pet.value.id}` }
    })
    return
  }

  if (!userStore.isVerified) {
    ElMessage.warning('请先完成实名认证')
    router.push('/profile/verification')
    return
  }

  router.push(`/adoption/apply/${pet.value.id}`)
}

const handleLike = async () => {
  if (!pet.value) return

  try {
    await api.pets.likePet(pet.value.id)
    pet.value.like_count = (pet.value.like_count || 0) + 1
    ElMessage.success('已添加到喜欢列表')
  } catch (error) {
    console.error('Failed to like pet:', error)
  }
}

const formatDistance = (distance) => {
  if (distance < 1) {
    return `${Math.round(distance * 1000)}m`
  }
  return `${distance.toFixed(1)}km`
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const getRecordTypeTag = (type) => {
  const typeMap = {
    'vaccination': 'success',
    'checkup': 'primary',
    'surgery': 'danger',
    'treatment': 'warning'
  }
  return typeMap[type] || 'info'
}

onMounted(() => {
  fetchPetDetail()
})
</script>

<style lang="scss" scoped>
.pet-detail-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.page-breadcrumb {
  background: white;
  padding: 20px 0;
  border-bottom: 1px solid #e4e7ed;
}

.breadcrumb-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.content-section {
  padding: 40px 20px;
}

.content-container {
  max-width: 1200px;
  margin: 0 auto;
}

.pet-detail-content {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: 40px;
  margin-bottom: 40px;
}

.pet-gallery-section {
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.main-image {
  border-radius: 12px;
  overflow: hidden;

  :deep(.el-carousel__container) {
    border-radius: 12px;
  }

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.thumbnail-list {
  display: flex;
  gap: 12px;
  margin-top: 16px;
  padding: 0 8px;
}

.thumbnail-item {
  width: 80px;
  height: 80px;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  border: 3px solid transparent;
  transition: all 0.3s ease;

  &.is-active {
    border-color: #667eea;
  }

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.pet-info-section {
  background: white;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.pet-header {
  margin-bottom: 24px;
}

.pet-name {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin: 0 0 12px;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.pet-stats {
  display: flex;
  gap: 24px;

  .stat {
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

.pet-basic-info {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  padding: 20px 0;
  border-top: 1px solid #f0f2f5;
  border-bottom: 1px solid #f0f2f5;
  margin-bottom: 24px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;

  .info-label {
    font-size: 13px;
    color: #909399;
  }

  .info-value {
    font-size: 15px;
    font-weight: 600;
    color: #303133;
    display: flex;
    align-items: center;
    gap: 4px;

    .el-icon {
      font-size: 18px;
    }
  }
}

.pet-location {
  padding: 20px;
  background: #f5f7fa;
  border-radius: 12px;
  margin-bottom: 24px;
}

.location-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;

  .el-icon {
    font-size: 18px;
    color: #667eea;
  }

  .location-label {
    font-size: 14px;
    font-weight: 600;
    color: #303133;
  }
}

.location-address {
  font-size: 14px;
  color: #606266;
  margin: 0 0 8px;
}

.location-distance {
  font-size: 13px;
  color: #667eea;
  font-weight: 500;
}

.pet-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.apply-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;

  &:hover {
    background: linear-gradient(135deg, #5a6fd6 0%, #6a4190 100%);
  }

  &:disabled {
    background: #c0c4cc;
  }
}

.detail-tabs {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);

  :deep(.el-tabs__header) {
    margin-bottom: 24px;
  }

  :deep(.el-tabs__item) {
    font-size: 16px;
    font-weight: 600;
  }
}

.tab-content {
  h3 {
    font-size: 20px;
    font-weight: 700;
    color: #303133;
    margin: 0 0 20px;
  }
}

.description-text {
  font-size: 15px;
  color: #606266;
  line-height: 2;
  margin: 0;
}

.requirements-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.requirement-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: #f5f7fa;
  border-radius: 12px;

  .check-icon {
    font-size: 24px;
    color: #67c23a;
    flex-shrink: 0;
  }

  span {
    font-size: 15px;
    color: #303133;
  }
}

.health-records {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.health-record-item {
  padding: 20px;
  background: #f5f7fa;
  border-radius: 12px;
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;

  .record-date {
    font-size: 13px;
    color: #909399;
  }
}

.record-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
}

.record-desc {
  font-size: 14px;
  color: #606266;
  margin: 0 0 12px;
  line-height: 1.6;
}

.record-details {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;

  .detail-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    color: #909399;

    .el-icon {
      font-size: 14px;
    }
  }
}

@media (max-width: 768px) {
  .pet-detail-content {
    grid-template-columns: 1fr;
  }

  .thumbnail-list {
    overflow-x: auto;
    padding-bottom: 8px;
  }

  .thumbnail-item {
    flex-shrink: 0;
  }
}
</style>
