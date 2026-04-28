<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-card">
        <div class="login-header">
          <div class="logo">
            <el-icon class="logo-icon"><PawPrint /></el-icon>
          </div>
          <h1 class="title">欢迎回来</h1>
          <p class="subtitle">登录您的账户，继续您的爱心之旅</p>
        </div>

        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          class="login-form"
          @keyup.enter="handleLogin"
        >
          <el-form-item prop="identifier">
            <el-input
              v-model="loginForm.identifier"
              placeholder="邮箱 / 手机号 / 用户名"
              size="large"
              prefix-icon="User"
            />
          </el-form-item>

          <el-form-item prop="password">
            <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="密码"
            size="large"
            prefix-icon="Lock"
            show-password
          />
          </el-form-item>

          <div class="form-options">
            <el-checkbox v-model="loginForm.rememberMe">记住我</el-checkbox>
            <router-link to="/forgot-password" class="forgot-link">忘记密码？</router-link>
          </div>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              @click="handleLogin"
              class="login-btn"
            >
              登录
            </el-button>
          </el-form-item>
        </el-form>

        <div class="divider">
          <span>其他登录方式</span>
        </div>

        <div class="third-party-login">
          <el-button class="third-party-btn wechat" @click="handleThirdPartyLogin('wechat')">
            <el-icon class="btn-icon"><ChatDotRound /></el-icon>
            微信登录
          </el-button>
          <el-button class="third-party-btn qq" @click="handleThirdPartyLogin('qq')">
            <el-icon class="btn-icon"><Picture /></el-icon>
            QQ登录
          </el-button>
          <el-button class="third-party-btn weibo" @click="handleThirdPartyLogin('weibo')">
            <el-icon class="btn-icon"><Share /></el-icon>
            微博登录
          </el-button>
        </div>

        <div class="register-link">
          还没有账户？
          <router-link to="/register">立即注册</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loginFormRef = ref(null)
const loading = ref(false)

const loginForm = reactive({
  identifier: '',
  password: '',
  rememberMe: false
})

const loginRules = {
  identifier: [
    { required: true, message: '请输入邮箱/手机号/用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 8, message: '密码长度不能少于8位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) {
    console.error('Login form ref is not available')
    return
  }
  
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await userStore.login(loginForm.identifier, loginForm.password)
        
        const redirect = route.query.redirect || '/'
        router.push(redirect)
      } catch (error) {
        console.error('Login failed:', error)
      } finally {
        loading.value = false
      }
    }
  })
}

const handleThirdPartyLogin = (provider) => {
  ElMessage.info(`${provider}登录功能开发中...')
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 40px 20px;
}

.login-container {
  width: 100%;
  max-width: 480px;
}

.login-card {
  background: white;
  border-radius: 24px;
  padding: 48px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
}

.login-header {
  text-align: center;
  margin-bottom: 36px;

  .logo {
    width: 72px;
    height: 72px;
    margin: 0 auto 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;

    .logo-icon {
      font-size: 36px;
      color: white;
    }
  }

  .title {
    font-size: 28px;
    font-weight: 700;
    color: #303133;
    margin-bottom: 12px;
  }

  .subtitle {
    font-size: 14px;
    color: #909399;
    margin: 0;
  }
}

.login-form {
  .el-input {
    --el-input-height: 48px;
  }

  .el-input__wrapper {
    padding: 0 16px;
    border-radius: 12px;
  }
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  .forgot-link {
    font-size: 14px;
    color: #667eea;
    text-decoration: none;

    &:hover {
      text-decoration: underline;
    }
  }
}

.login-btn {
  width: 100%;
  height: 48px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;

  &:hover {
    background: linear-gradient(135deg, #5a6fd6 0%, #6a4190 100%);
  }
}

.divider {
  display: flex;
  align-items: center;
  margin: 32px 0;

  &::before,
  &::after {
    content: '';
    flex: 1;
    height: 1px;
    background: #e4e7ed;
  }

  span {
    padding: 0 16px;
    font-size: 13px;
    color: #909399;
  }
}

.third-party-login {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.third-party-btn {
  flex: 1;
  height: 44px;
  border-radius: 12px;
  font-size: 14px;

  .btn-icon {
    margin-right: 6px;
    font-size: 18px;
  }

  &.wechat {
    background: #07c160;
    border-color: #07c160;
    color: white;

    &:hover {
      background: #06ad56;
      border-color: #06ad56;
    }
  }

  &.qq {
    background: #12b7f5;
    border-color: #12b7f5;
    color: white;

    &:hover {
      background: #0fa5dd;
      border-color: #0fa5dd;
    }
  }

  &.weibo {
    background: #eb7350;
    border-color: #eb7350;
    color: white;

    &:hover {
      background: #d46748;
      border-color: #d46748;
    }
  }
}

.register-link {
  text-align: center;
  font-size: 14px;
  color: #909399;

  router-link {
    color: #667eea;
    text-decoration: none;
    font-weight: 500;

    &:hover {
      text-decoration: underline;
    }
  }
}

@media (max-width: 480px) {
  .login-card {
    padding: 32px 24px;
  }

  .third-party-login {
    flex-direction: column;
  }
}
</style>
