<template>
  <div class="not-found-page">
    <div class="not-found-container">
      <div class="not-found-content">
        <div class="error-icon">
          <el-icon><Warning /></el-icon>
        </div>
        <h1 class="error-code">404</h1>
        <h2 class="error-title">页面不存在</h2>
        <p class="error-desc">
          抱歉，您访问的页面不存在或已被移除。
          请检查您输入的网址是否正确，或返回首页继续浏览。
        </p>
        <div class="error-actions">
          <el-button type="primary" size="large" @click="goHome">
            <el-icon><House /></el-icon>
            返回首页
          </el-button>
          <el-button size="large" @click="goBack">
            <el-icon><ArrowLeft /></el-icon>
            返回上一页
          </el-button>
        </div>
      </div>
      <div class="not-found-illustration">
        <img :src="illustrationUrl" alt="404 Illustration" />
      </div>
    </div>
    <AppFooter />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import AppFooter from '@/components/layout/AppFooter.vue'

const router = useRouter()

const illustrationUrl = ref(
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cute%20lost%20dog%20looking%20for%20home%20illustration%20friendly%20style&image_size=square_hd'
)

const goHome = () => {
  router.push('/')
}

const goBack = () => {
  router.back()
}
</script>

<style lang="scss" scoped>
.not-found-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
}

.not-found-container {
  flex: 1;
  max-width: 1200px;
  margin: 0 auto;
  padding: 100px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 60px;
}

.not-found-content {
  flex: 1;
  max-width: 500px;
}

.error-icon {
  width: 80px;
  height: 80px;
  margin-bottom: 24px;
  background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;

  .el-icon {
    font-size: 48px;
    color: white;
  }
}

.error-code {
  font-size: 120px;
  font-weight: 800;
  line-height: 1;
  margin: 0 0 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.error-title {
  font-size: 32px;
  font-weight: 700;
  color: #303133;
  margin: 0 0 16px;
}

.error-desc {
  font-size: 16px;
  color: #606266;
  line-height: 1.8;
  margin: 0 0 40px;
}

.error-actions {
  display: flex;
  gap: 16px;
}

.el-button {
  height: 52px;
  padding: 0 32px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;

  &--primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;

    &:hover {
      background: linear-gradient(135deg, #5a6fd6 0%, #6a4190 100%);
    }
  }

  .el-icon {
    margin-right: 8px;
  }
}

.not-found-illustration {
  flex: 1;
  display: flex;
  justify-content: center;

  img {
    max-width: 400px;
    width: 100%;
    border-radius: 24px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
  }
}

@media (max-width: 768px) {
  .not-found-container {
    flex-direction: column-reverse;
    text-align: center;
    padding: 60px 20px;
  }

  .error-actions {
    justify-content: center;
  }

  .not-found-illustration {
    img {
      max-width: 280px;
    }
  }

  .error-code {
    font-size: 80px;
  }

  .error-title {
    font-size: 24px;
  }
}
</style>
