<template>
  <div class="pet-list-page">
    <AppHeader />

    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">领养中心</h1>
        <p class="page-subtitle">找到您心仪的宠物，给它们一个温暖的家</p>
      </div>
    </div>

    <div class="search-section">
      <div class="search-container">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索宠物名称、品种..."
          size="large"
          prefix-icon="Search"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
          class="search-input"
        >
          <template #suffix>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
          </template>
        </el-input>
      </div>
    </div>

    <div class="filter-section">
      <div class="filter-container">
        <div class="filter-row">
          <div class="filter-item">
            <span class="filter-label">分类：</span>
            <el-select v-model="filters.category_id" placeholder="全部分类" size="large" clearable @change="handleFilterChange">
              <el-option
                v-for="category in categories"
                :key="category.id"
                :label="category.name"
                :value="category.id"
              />
            </el-select>
          </div>

          <div class="filter-item">
            <span class="filter-label">性别：</span>
            <el-select v-model="filters.gender" placeholder="全部" size="large" clearable @change="handleFilterChange">
              <el-option label="公" value="公" />
              <el-option label="母" value="母" />
            </el-select>
          </div>

          <div class="filter-item">
            <span class="filter-label">年龄：</span>
            <el-select v-model="filters.age_range" placeholder="全部" size="large" clearable @change="handleFilterChange">
              <el-option label="幼崽(1岁以下)" value="puppy" />
              <el-option label="成年(1-7岁)" value="adult" />
              <el-option label="老年(7岁以上)" value="senior" />
            </el-select>
          </div>

          <div class="filter-item">
            <span class="filter-label">排序：</span>
            <el-select v-model="filters.sort_by" size="large" @change="handleFilterChange">
              <el-option label="最新发布" value="created_at" />
              <el-option label="最多浏览" value="view_count" />
              <el-option label="最多点赞" value="like_count" />
            </el-select>
          </div>
        </div>

        <div class="filter-row location-filter" v-if="showLocationFilter">
          <div class="filter-item">
            <span class="filter-label">位置：</span>
            <el-input v-model="locationAddress" placeholder="输入您的位置" size="large" class="location-input" />
            <el-button @click="getCurrentLocation" :loading="gettingLocation">
              <el-icon><Location /></el-icon>
              获取当前位置
            </el-button>
            <el-input-number v-model="filters.radius" :min="1" :max="200" size="large" :controls="false" />
            <span class="unit-label">公里内</span>
          </div>
        </div>
      </div>
    </div>

    <div class="content-section">
      <div class="content-container">
        <div class="results-header">
          <span class="results-count">共 {{ total }} 只宠物</span>
          <el-radio-group v-model="viewMode" size="large">
            <el-radio-button label="grid">
              <el-icon><Grid /></el-icon>
            </el-radio-button>
            <el-radio-button label="list">
              <el-icon><List /></el-icon>
            </el-radio-button>
          </el-radio-group>
        </div>

        <div class="pets-grid" v-if="viewMode === 'grid'" v-loading="loading">
          <div
            v-for="pet in pets"
            :key="pet.id"
            class="pet-card"
            @click="goToDetail(pet.id)"
          >
            <div class="pet-image">
              <img :src="pet.primary_image?.image_url || defaultPetImage" :alt="pet.name" />
              <div v-if="pet.is_featured" class="featured-badge">推荐</div>
              <div v-if="pet.distance !== undefined" class="distance-badge">
                {{ formatDistance(pet.distance) }}
              </div>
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
              <div class="pet-stats">
                <span class="stat">
                  <el-icon><View /></el-icon>
                  {{ pet.view_count || 0 }}
                </span>
                <span class="stat">
                  <el-icon><Heart /></el-icon>
                  {{ pet.like_count || 0 }}
                </span>
              </div>
            </div>
          </div>

          <el-empty v-if="pets.length === 0 && !loading" description="暂无符合条件的宠物" />
        </div>

        <div class="pets-list" v-else v-loading="loading">
          <div
            v-for="pet in pets"
            :key="pet.id"
            class="pet-list-item"
            @click="goToDetail(pet.id)"
          >
            <div class="pet-image">
              <img :src="pet.primary_image?.image_url || defaultPetImage" :alt="pet.name" />
            </div>
            <div class="pet-content">
              <div class="pet-header">
                <h3 class="pet-name">
                  {{ pet.name }}
                  <el-tag v-if="pet.is_featured" type="warning" size="small">推荐</el-tag>
                </h3>
                <div class="pet-stats">
                  <span class="stat">
                    <el-icon><View /></el-icon>
                    {{ pet.view_count || 0 }}
                  </span>
                  <span class="stat">
                    <el-icon><Heart /></el-icon>
                    {{ pet.like_count || 0 }}
                  </span>
                </div>
              </div>
              <div class="pet-meta">
                <span class="meta-item">
                  <el-icon><Promotion /></el-icon>
                  品种：{{ pet.breed || '未知' }}
                </span>
                <span class="meta-item">
                  <el-icon><Timer /></el-icon>
                  年龄：{{ pet.age || '未知' }}
                </span>
                <span class="meta-item">
                  <el-icon><Male v-if="pet.gender === '公'" /><Female v-else-if="pet.gender === '母'" /><Question v-else /></el-icon>
                  性别：{{ pet.gender || '未知' }}
                </span>
                <span class="meta-item" v-if="pet.weight">
                  <el-icon><ScaleToOriginal /></el-icon>
                  体重：{{ pet.weight }}kg
                </span>
                <span class="meta-item" v-if="pet.distance !== undefined">
                  <el-icon><Location /></el-icon>
                  距离：{{ formatDistance(pet.distance) }}
                </span>
              </div>
              <p class="pet-description">{{ truncateText(pet.description, 150) }}</p>
            </div>
          </div>

          <el-empty v-if="pets.length === 0 && !loading" description="暂无符合条件的宠物" />
        </div>

        <div class="pagination-container" v-if="total > 0">
          <el-pagination
            v-model:current-page="filters.page"
            v-model:page-size="filters.per_page"
            :page-sizes="[20, 40, 60, 100]"
            :total="total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="fetchPets"
            @current-change="fetchPets"
          />
        </div>
      </div>
    </div>

    <AppFooter />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import api from '@/api'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'

const router = useRouter()
const route = useRoute()

const loading = ref(false)
const gettingLocation = ref(false)
const pets = ref([])
const categories = ref([])
const total = ref(0)
const searchKeyword = ref('')
const locationAddress = ref('')
const viewMode = ref('grid')
const showLocationFilter = ref(false)

const defaultPetImage = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20dog%20and%20cat%20together%20friendly%20portrait&image_size=square_hd'

const filters = reactive({
  page: 1,
  per_page: 20,
  category_id: null,
  gender: null,
  age_range: null,
  sort_by: 'created_at',
  sort_order: 'desc',
  lat: null,
  lon: null,
  radius: 50
})

const fetchCategories = async () => {
  try {
    const response = await api.pets.getCategories()
    categories.value = response.categories
  } catch (error) {
    console.error('Failed to fetch categories:', error)
    categories.value = [
      { id: 1, name: '狗' },
      { id: 2, name: '猫' },
      { id: 3, name: '兔子' },
      { id: 4, name: '鸟类' },
      { id: 5, name: '其他' }
    ]
  }
}

const fetchPets = async () => {
  loading.value = true
  try {
    const params = { ...filters }
    
    if (searchKeyword.value) {
      params.keyword = searchKeyword.value
    }
    
    // 移除 null 值的参数
    Object.keys(params).forEach(key => {
      if (params[key] === null || params[key] === undefined) {
        delete params[key]
      }
    })
    
    const response = await api.pets.getPets(params)
    pets.value = response.pets
    total.value = response.total
  } catch (error) {
    console.error('Failed to fetch pets:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  filters.page = 1
  fetchPets()
}

const handleFilterChange = () => {
  filters.page = 1
  fetchPets()
}

const getCurrentLocation = () => {
  if (!navigator.geolocation) {
    ElMessage.warning('您的浏览器不支持地理位置功能')
    return
  }
  
  gettingLocation.value = true
  navigator.geolocation.getCurrentPosition(
    (position) => {
      filters.lat = position.coords.latitude
      filters.lon = position.coords.longitude
      showLocationFilter.value = true
      gettingLocation.value = false
      filters.page = 1
      fetchPets()
    },
    (error) => {
      gettingLocation.value = false
      ElMessage.warning('无法获取您的位置，请手动输入')
    }
  )
}

const truncateText = (text, maxLength) => {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

const formatDistance = (distance) => {
  if (distance < 1) {
    return `${Math.round(distance * 1000)}m`
  }
  return `${distance.toFixed(1)}km`
}

const goToDetail = (id) => {
  router.push(`/pets/${id}`)
}

onMounted(() => {
  fetchCategories()
  
  // 检查路由参数
  const categoryId = route.query.category
  if (categoryId) {
    filters.category_id = parseInt(categoryId)
  }
  
  fetchPets()
})
</script>

<style lang="scss" scoped>
.pet-list-page {
  min-height: 100vh;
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
  font-size: 42px;
  font-weight: 700;
  color: white;
  margin-bottom: 16px;
}

.page-subtitle {
  font-size: 18px;
  color: rgba(255, 255, 255, 0.9);
  margin: 0;
}

.search-section {
  background: white;
  padding: 30px 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.search-container {
  max-width: 800px;
  margin: 0 auto;
}

.search-input {
  :deep(.el-input__wrapper) {
    border-radius: 50px;
    padding: 8px 20px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  }
}

.filter-section {
  background: #f5f7fa;
  padding: 24px 20px;
  border-bottom: 1px solid #e4e7ed;
}

.filter-container {
  max-width: 1200px;
  margin: 0 auto;
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: center;

  &.location-filter {
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid #e4e7ed;
  }
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 8px;

  .filter-label {
    font-size: 14px;
    font-weight: 500;
    color: #606266;
  }
}

.location-input {
  width: 250px;
}

.unit-label {
  font-size: 14px;
  color: #606266;
}

.content-section {
  padding: 40px 20px;
}

.content-container {
  max-width: 1200px;
  margin: 0 auto;
}

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  .results-count {
    font-size: 15px;
    color: #606266;
    font-weight: 500;
  }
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

.distance-badge {
  position: absolute;
  top: 16px;
  left: 16px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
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

.pet-stats {
  display: flex;
  gap: 16px;
  padding-top: 12px;
  border-top: 1px solid #f0f2f5;
}

.stat {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;

  .el-icon {
    font-size: 14px;
  }
}

.pets-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.pet-list-item {
  display: flex;
  gap: 24px;
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    transform: translateX(8px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
  }

  .pet-image {
    width: 200px;
    height: 160px;
    flex-shrink: 0;
    border-radius: 12px;
    overflow: hidden;

    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }
}

.pet-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.pet-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.pet-list-item .pet-name {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  margin-bottom: 0;
}

.pet-list-item .pet-stats {
  padding-top: 0;
  border-top: none;
  gap: 20px;
}

.pet-list-item .pet-description {
  margin-top: auto;
  padding-top: 12px;
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  margin: 0;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 40px;
}

@media (max-width: 768px) {
  .page-title {
    font-size: 32px;
  }

  .filter-row {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-item {
    .filter-label {
      min-width: auto;
    }
  }

  .pets-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }

  .pet-list-item {
    flex-direction: column;

    .pet-image {
      width: 100%;
      height: 200px;
    }
  }
}
</style>
