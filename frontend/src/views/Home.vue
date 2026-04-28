<template>
  <div class="home-page">
    <AppHeader />
    
    <section class="hero-section">
      <div class="hero-content">
        <h1 class="hero-title">让每一个生命都有一个温暖的家</h1>
        <p class="hero-subtitle">我们致力于为流浪动物找到爱心家庭，帮助它们开启新的生活</p>
        <div class="hero-actions">
          <el-button type="primary" size="large" @click="goToPets">
            浏览宠物
          </el-button>
          <el-button size="large" @click="goToDonation">
            公益捐赠
          </el-button>
        </div>
      </div>
      <div class="hero-stats">
        <div class="stat-item">
          <div class="stat-number">{{ statistics.totalPets || 0 }}</div>
          <div class="stat-label">待领养宠物</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ statistics.adoptedPets || 0 }}</div>
          <div class="stat-label">已成功领养</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ statistics.totalDonations || 0 }}</div>
          <div class="stat-label">累计捐赠(元)</div>
        </div>
      </div>
    </section>

    <section class="featured-section">
      <div class="section-header">
        <h2 class="section-title">推荐宠物</h2>
        <el-button type="text" @click="goToPets">
          查看更多 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>
      <div class="pets-grid" v-loading="loadingFeatured">
        <div v-for="pet in featuredPets" :key="pet.id" class="pet-card" @click="goToPetDetail(pet.id)">
          <div class="pet-image">
            <img :src="pet.primary_image?.image_url || defaultPetImage" :alt="pet.name" />
            <div v-if="pet.is_featured" class="featured-badge">推荐</div>
          </div>
          <div class="pet-info">
            <h3 class="pet-name">{{ pet.name }}</h3>
            <div class="pet-meta">
              <span class="meta-item">
                <el-icon><Promotion /></el-icon>
                {{ pet.breed || '未知品种' }}
              </span>
              <span class="meta-item">
                <el-icon><Timer /></el-icon>
                {{ pet.age || '未知年龄' }}
              </span>
              <span class="meta-item">
                <el-icon><Male v-if="pet.gender === '公'" /><Female v-else-if="pet.gender === '母'" /><Question v-else /></el-icon>
                {{ pet.gender || '未知' }}
              </span>
            </div>
            <p class="pet-description">{{ truncateText(pet.description, 60) }}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="categories-section">
      <div class="section-header">
        <h2 class="section-title">按分类浏览</h2>
      </div>
      <div class="categories-grid" v-loading="loadingCategories">
        <div v-for="category in categories" :key="category.id" class="category-card" @click="filterByCategory(category.id)">
          <div class="category-icon">
            <el-icon v-if="category.name === '狗'"><Dog /></el-icon>
            <el-icon v-else-if="category.name === '猫'"><Cat /></el-icon>
            <el-icon v-else-if="category.name === '兔子'"><Elephant /></el-icon>
            <el-icon v-else-if="category.name === '鸟类'"><ChatDotRound /></el-icon>
            <el-icon v-else><Question /></el-icon>
          </div>
          <h3 class="category-name">{{ category.name }}</h3>
          <p class="category-desc">{{ category.description }}</p>
        </div>
      </div>
    </section>

    <section class="process-section">
      <div class="section-header">
        <h2 class="section-title">领养流程</h2>
      </div>
      <div class="process-steps">
        <div class="step-item">
          <div class="step-number">1</div>
          <div class="step-content">
            <h3>浏览选择</h3>
            <p>浏览平台上的宠物信息，找到您心仪的宠物</p>
          </div>
        </div>
        <div class="step-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
        <div class="step-item">
          <div class="step-number">2</div>
          <div class="step-content">
            <h3>实名认证</h3>
            <p>完成实名认证，确保领养者的真实性</p>
          </div>
        </div>
        <div class="step-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
        <div class="step-item">
          <div class="step-number">3</div>
          <div class="step-content">
            <h3>提交申请</h3>
            <p>填写领养申请表，上传相关证明材料</p>
          </div>
        </div>
        <div class="step-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
        <div class="step-item">
          <div class="step-number">4</div>
          <div class="step-content">
            <h3>家访审核</h3>
            <p>工作人员进行家访，确认领养条件</p>
          </div>
        </div>
        <div class="step-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
        <div class="step-item">
          <div class="step-number">5</div>
          <div class="step-content">
            <h3>完成领养</h3>
            <p>签订领养协议，接心爱的宠物回家</p>
          </div>
        </div>
      </div>
    </section>

    <section class="activities-section">
      <div class="section-header">
        <h2 class="section-title">近期活动</h2>
        <el-button type="text" @click="goToActivities">
          查看更多 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>
      <div class="activities-grid">
        <div v-for="activity in activities" :key="activity.id" class="activity-card">
          <div class="activity-image">
            <img :src="activity.image_url" :alt="activity.title" />
            <div class="activity-date">
              <span class="day">{{ formatActivityDate(activity.start_date, 'day') }}</span>
              <span class="month">{{ formatActivityDate(activity.start_date, 'month') }}</span>
            </div>
          </div>
          <div class="activity-info">
            <h3 class="activity-title">{{ activity.title }}</h3>
            <p class="activity-desc">{{ truncateText(activity.description, 80) }}</p>
            <div class="activity-meta">
              <span class="meta-item">
                <el-icon><Location /></el-icon>
                {{ activity.location }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="cta-section">
      <div class="cta-content">
        <h2>一起为流浪动物创造更美好的未来</h2>
        <p>无论是领养、捐赠还是成为志愿者，您的每一份爱心都能改变一个生命的命运</p>
        <div class="cta-actions">
          <el-button type="primary" size="large" @click="goToPets">
            开始领养之旅
          </el-button>
          <el-button size="large" @click="goToCommunity">
            加入社区
          </el-button>
        </div>
      </div>
    </section>

    <AppFooter />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'

const router = useRouter()

const loadingFeatured = ref(false)
const loadingCategories = ref(false)
const featuredPets = ref([])
const categories = ref([])
const activities = ref([])
const statistics = ref({
  totalPets: 0,
  adoptedPets: 0,
  totalDonations: 0
})

const defaultPetImage = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20together%20friendly%20portrait&image_size=square_hd'

const fetchFeaturedPets = async () => {
  loadingFeatured.value = true
  try {
    const response = await api.pets.getFeaturedPets(8)
    featuredPets.value = response.pets
  } catch (error) {
    console.error('Failed to fetch featured pets:', error)
  } finally {
    loadingFeatured.value = false
  }
}

const fetchCategories = async () => {
  loadingCategories.value = true
  try {
    const response = await api.pets.getCategories()
    categories.value = response.categories
  } catch (error) {
    console.error('Failed to fetch categories:', error)
    categories.value = [
      { id: 1, name: '狗', description: '可爱的狗狗们' },
      { id: 2, name: '猫', description: '可爱的猫咪们' },
      { id: 3, name: '兔子', description: '可爱的兔子们' },
      { id: 4, name: '鸟类', description: '可爱的鸟类' },
      { id: 5, name: '其他', description: '其他小动物' }
    ]
  } finally {
    loadingCategories.value = false
  }
}

const fetchActivities = () => {
  activities.value = [
    {
      id: 1,
      title: '周末领养日',
      description: '每周六下午在朝阳公园举办领养日活动，欢迎前来与可爱的宠物们互动！',
      image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=outdoor%20pet%20adoption%20event%20with%20happy%20people%20and%20dogs&image_size=landscape_16_9',
      start_date: '2024-05-04',
      location: '北京市朝阳公园'
    },
    {
      id: 2,
      title: '宠物护理讲座',
      description: '专业兽医为您讲解宠物日常护理知识，包括饮食、健康、行为训练等内容。',
      image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=veterinarian%20giving%20pet%20care%20presentation%20workshop&image_size=landscape_16_9',
      start_date: '2024-05-10',
      location: '北京市海淀区社区中心'
    },
    {
      id: 3,
      title: '志愿者招募',
      description: '加入我们的志愿者团队，帮助照顾流浪动物，参与领养活动，为公益事业贡献力量！',
      image_url: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=group%20of%20volunteers%20with%20dogs%20at%20animal%20shelter&image_size=landscape_16_9',
      start_date: '2024-05-01',
      location: '全市各救助站'
    }
  ]
}

const truncateText = (text, maxLength) => {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

const formatActivityDate = (dateStr, format) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  if (format === 'day') return date.getDate()
  if (format === 'month') {
    const months = ['一月', '二月', '三月', '四月', '五月', '六月', '七月', '八月', '九月', '十月', '十一月', '十二月']
    return months[date.getMonth()]
  }
  return date.toLocaleDateString('zh-CN')
}

const goToPets = () => router.push('/pets')
const goToDonation = () => router.push('/donation')
const goToCommunity = () => router.push('/community')
const goToActivities = () => router.push('/activities')
const goToPetDetail = (id) => router.push(`/pets/${id}`)
const filterByCategory = (categoryId) => router.push({ path: '/pets', query: { category: categoryId } })

onMounted(() => {
  fetchFeaturedPets()
  fetchCategories()
  fetchActivities()
})
</script>

<style lang="scss" scoped>
.home-page {
  min-height: 100vh;
}

.hero-section {
  position: relative;
  min-height: 600px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 40px 20px;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: url('https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=soft%20paw%20prints%20pattern%20transparent%20background&image_size=landscape_16_9') repeat;
    opacity: 0.1;
  }
}

.hero-content {
  position: relative;
  z-index: 1;
  text-align: center;
  max-width: 800px;
  margin-bottom: 60px;
}

.hero-title {
  font-size: 48px;
  font-weight: 700;
  color: white;
  margin-bottom: 20px;
  line-height: 1.3;
}

.hero-subtitle {
  font-size: 20px;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 40px;
  line-height: 1.6;
}

.hero-actions {
  display: flex;
  gap: 20px;
  justify-content: center;

  .el-button {
    padding: 14px 36px;
    font-size: 16px;
    border-radius: 50px;
    font-weight: 500;
  }

  .el-button--primary {
    background: white;
    border-color: white;
    color: #667eea;

    &:hover {
      background: rgba(255, 255, 255, 0.9);
      border-color: rgba(255, 255, 255, 0.9);
    }
  }

  .el-button--default {
    background: transparent;
    border-color: white;
    color: white;

    &:hover {
      background: rgba(255, 255, 255, 0.1);
    }
  }
}

.hero-stats {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 80px;
  padding: 30px 60px;
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(10px);
  border-radius: 20px;
}

.stat-item {
  text-align: center;
}

.stat-number {
  font-size: 48px;
  font-weight: 700;
  color: white;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 40px;
}

.section-title {
  font-size: 32px;
  font-weight: 700;
  color: #303133;
}

.featured-section,
.categories-section,
.process-section,
.activities-section {
  padding: 80px 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.pets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
}

.pet-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
  }
}

.pet-image {
  position: relative;
  height: 220px;
  overflow: hidden;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.featured-badge {
  position: absolute;
  top: 16px;
  right: 16px;
  background: linear-gradient(135deg, #f59e0b, #d97706);
  color: white;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.pet-info {
  padding: 20px;
}

.pet-name {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.pet-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 12px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;

  .el-icon {
    font-size: 14px;
  }
}

.pet-description {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  margin: 0;
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 24px;
}

.category-card {
  background: white;
  padding: 40px 24px;
  border-radius: 16px;
  text-align: center;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

    .category-icon,
    .category-name,
    .category-desc {
      color: white;
    }
  }
}

.category-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: linear-gradient(135deg, #f0f2f5 0%, #e4e7ed 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  color: #667eea;
  transition: all 0.3s ease;
}

.category-name {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
  transition: color 0.3s ease;
}

.category-desc {
  font-size: 14px;
  color: #909399;
  margin: 0;
  transition: color 0.3s ease;
}

.process-section {
  background: #f5f7fa;
  margin: 0 -20px;
  padding: 80px 20px;

  .section-header {
    max-width: 1200px;
    margin: 0 auto 60px;
  }
}

.process-steps {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
}

.step-item {
  flex: 1;
  text-align: center;
  min-width: 140px;
}

.step-number {
  width: 60px;
  height: 60px;
  margin: 0 auto 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 700;
}

.step-content h3 {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 10px;
}

.step-content p {
  font-size: 14px;
  color: #909399;
  line-height: 1.6;
  margin: 0;
}

.step-arrow {
  display: flex;
  align-items: center;
  padding-top: 20px;
  color: #c0c4cc;
  font-size: 24px;
}

.activities-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 24px;
}

.activity-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
  }
}

.activity-image {
  position: relative;
  height: 200px;
  overflow: hidden;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.activity-date {
  position: absolute;
  bottom: 16px;
  left: 16px;
  background: rgba(255, 255, 255, 0.95);
  padding: 8px 16px;
  border-radius: 12px;
  text-align: center;

  .day {
    display: block;
    font-size: 24px;
    font-weight: 700;
    color: #667eea;
  }

  .month {
    display: block;
    font-size: 12px;
    color: #909399;
  }
}

.activity-info {
  padding: 20px;
}

.activity-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.activity-desc {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 12px;
}

.cta-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 80px 20px;
  text-align: center;
}

.cta-content {
  max-width: 800px;
  margin: 0 auto;
}

.cta-content h2 {
  font-size: 36px;
  font-weight: 700;
  color: white;
  margin-bottom: 20px;
}

.cta-content p {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 40px;
  line-height: 1.6;
}

.cta-actions {
  display: flex;
  gap: 20px;
  justify-content: center;

  .el-button {
    padding: 14px 36px;
    font-size: 16px;
    border-radius: 50px;
    font-weight: 500;
  }

  .el-button--primary {
    background: white;
    border-color: white;
    color: #667eea;
  }

  .el-button--default {
    background: transparent;
    border-color: white;
    color: white;
  }
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 32px;
  }

  .hero-subtitle {
    font-size: 16px;
  }

  .hero-actions {
    flex-direction: column;
    align-items: center;
  }

  .hero-stats {
    flex-direction: column;
    gap: 30px;
  }

  .process-steps {
    flex-direction: column;
    align-items: center;
  }

  .step-arrow {
    transform: rotate(90deg);
    padding: 20px 0;
  }

  .activities-grid {
    grid-template-columns: 1fr;
  }
}
</style>
