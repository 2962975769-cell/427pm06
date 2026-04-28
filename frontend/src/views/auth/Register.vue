<template>
  <div class="register-page">
    <div class="register-container">
      <div class="register-card">
        <div class="register-header">
          <div class="logo">
            <el-icon class="logo-icon"><PawPrint /></el-icon>
          </div>
          <h1 class="title">创建账户</h1>
          <p class="subtitle">加入我们，一起帮助流浪动物找到温暖的家</p>
        </div>

        <el-steps :active="currentStep" align-center class="register-steps">
          <el-step title="基本信息" />
          <el-step title="设置密码" />
          <el-step title="完成注册" />
        </el-steps>

        <div v-show="currentStep === 0" class="step-content">
          <el-form
            ref="step1FormRef"
            :model="registerForm"
            :rules="step1Rules"
            class="register-form"
          >
            <el-form-item prop="username">
              <el-input
                v-model="registerForm.username"
                placeholder="用户名"
                size="large"
                prefix-icon="User"
              />
            </el-form-item>

            <el-form-item prop="email">
              <el-input
                v-model="registerForm.email"
                placeholder="邮箱地址"
                size="large"
                prefix-icon="Message"
              />
            </el-form-item>

            <el-form-item prop="phone">
              <el-input
                v-model="registerForm.phone"
                placeholder="手机号（选填）"
                size="large"
                prefix-icon="Phone"
              />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                size="large"
                @click="goToStep2"
                class="next-btn"
              >
                下一步
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <div v-show="currentStep === 1" class="step-content">
          <el-form
            ref="step2FormRef"
            :model="registerForm"
            :rules="step2Rules"
            class="register-form"
          >
            <el-form-item prop="password">
              <el-input
                v-model="registerForm.password"
                type="password"
                placeholder="设置密码"
                size="large"
                prefix-icon="Lock"
                show-password
              />
              <div class="password-hint">
                密码需包含大小写字母和数字，至少8位
              </div>
            </el-form-item>

            <el-form-item prop="confirmPassword">
              <el-input
                v-model="registerForm.confirmPassword"
                type="password"
                placeholder="确认密码"
                size="large"
                prefix-icon="Lock"
                show-password
              />
            </el-form-item>

            <el-form-item>
              <el-checkbox v-model="registerForm.agreed" class="agreement-checkbox">
                我已阅读并同意
                <a href="#" class="agreement-link">《用户协议》</a>
                和
                <a href="#" class="agreement-link">《隐私政策》</a>
              </el-checkbox>
            </el-form-item>

            <div class="step-actions">
              <el-button size="large" @click="currentStep = 0" class="prev-btn">
                上一步
              </el-button>
              <el-button
                type="primary"
                size="large"
                :loading="loading"
                @click="handleRegister"
                class="next-btn"
              >
                注册
              </el-button>
            </div>
          </el-form>
        </div>

        <div v-show="currentStep === 2" class="step-content success-content">
          <div class="success-icon">
            <el-icon><CircleCheck /></el-icon>
          </div>
          <h2 class="success-title">注册成功！</h2>
          <p class="success-desc">欢迎加入爱心领养平台！</p>
          <div class="success-actions">
            <el-button type="primary" size="large" @click="goToLogin">
              立即登录
            </el-button>
            <el-button size="large" @click="goToHome">
              浏览首页
            </el-button>
          </div>
        </div>

        <div class="divider" v-if="currentStep < 2">
          <span>其他注册方式</span>
        </div>

        <div class="third-party-login" v-if="currentStep < 2">
          <el-button class="third-party-btn wechat" @click="handleThirdPartyLogin('wechat')">
            <el-icon class="btn-icon"><ChatDotRound /></el-icon>
            微信注册
          </el-button>
          <el-button class="third-party-btn qq" @click="handleThirdPartyLogin('qq')">
            <el-icon class="btn-icon"><Picture /></el-icon>
            QQ注册
          </el-button>
          <el-button class="third-party-btn weibo" @click="handleThirdPartyLogin('weibo')">
            <el-icon class="btn-icon"><Share /></el-icon>
            微博注册
          </el-button>
        </div>

        <div class="login-link" v-if="currentStep < 2">
          已有账户？
          <router-link to="/login">立即登录</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const step1FormRef = ref(null)
const step2FormRef = ref(null)
const loading = ref(false)
const currentStep = ref(0)

const registerForm = reactive({
  username: '',
  email: '',
  phone: '',
  password: '',
  confirmPassword: '',
  agreed: false
})

const validateUsername = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入用户名'))
  } else if (value.length < 3) {
    callback(new Error('用户名至少3个字符'))
  } else if (value.length > 20) {
    callback(new Error('用户名不能超过20个字符'))
  } else {
    callback()
  }
}

const validateEmail = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入邮箱地址'))
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
    callback(new Error('请输入有效的邮箱地址'))
  } else {
    callback()
  }
}

const validatePassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入密码'))
  } else if (value.length < 8) {
    callback(new Error('密码至少8个字符'))
  } else if (!/[A-Z]/.test(value)) {
    callback(new Error('密码需包含大写字母'))
  } else if (!/[a-z]/.test(value)) {
    callback(new Error('密码需包含小写字母'))
  } else if (!/[0-9]/.test(value)) {
    callback(new Error('密码需包含数字'))
  } else {
    callback()
  }
}

const validateConfirmPassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请确认密码'))
  } else if (value !== registerForm.password) {
    callback(new Error('两次密码输入不一致'))
  } else {
    callback()
  }
}

const validateAgreed = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请阅读并同意用户协议和隐私政策'))
  } else {
    callback()
  }
}

const step1Rules = {
  username: [{ validator: validateUsername, trigger: 'blur' }],
  email: [{ validator: validateEmail, trigger: 'blur' }]
}

const step2Rules = {
  password: [{ validator: validatePassword, trigger: 'blur' }],
  confirmPassword: [{ validator: validateConfirmPassword, trigger: 'blur' }],
  agreed: [{ validator: validateAgreed, trigger: 'change' }]
}

const goToStep2 = async () => {
  if (!step1FormRef.value) return
  
  await step1FormRef.value.validate((valid) => {
    if (valid) {
      currentStep.value = 1
    }
  })
}

const handleRegister = async () => {
  if (!step2FormRef.value) return
  
  await step2FormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await userStore.register({
          username: registerForm.username,
          email: registerForm.email,
          phone: registerForm.phone || undefined,
          password: registerForm.password
        })
        
        currentStep.value = 2
      } catch (error) {
        console.error('Registration failed:', error)
      } finally {
        loading.value = false
      }
    }
  })
}

const handleThirdPartyLogin = (provider) => {
  ElMessage.info(`${provider}注册功能开发中...`)
}

const goToLogin = () => router.push('/login')
const goToHome = () => router.push('/')
</script>

<style lang="scss" scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 40px 20px;
}

.register-container {
  width: 100%;
  max-width: 520px;
}

.register-card {
  background: white;
  border-radius: 24px;
  padding: 48px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
}

.register-header {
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

.register-steps {
  margin-bottom: 36px;
}

.step-content {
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

.register-form {
  .el-input {
    --el-input-height: 48px;
  }

  .el-input__wrapper {
    padding: 0 16px;
    border-radius: 12px;
  }
}

.password-hint {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.agreement-checkbox {
  :deep(.el-checkbox__label) {
    font-size: 13px;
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

.step-actions {
  display: flex;
  gap: 12px;
  margin-top: 24px;
}

.prev-btn,
.next-btn {
  flex: 1;
  height: 48px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
}

.next-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;

  &:hover {
    background: linear-gradient(135deg, #5a6fd6 0%, #6a4190 100%);
  }
}

.success-content {
  text-align: center;
  padding: 20px 0;
}

.success-icon {
  width: 96px;
  height: 96px;
  margin: 0 auto 24px;
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;

  .el-icon {
    font-size: 56px;
    color: white;
  }
}

.success-title {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 12px;
}

.success-desc {
  font-size: 16px;
  color: #909399;
  margin-bottom: 32px;
}

.success-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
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

.login-link {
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
  .register-card {
    padding: 32px 24px;
  }

  .third-party-login {
    flex-direction: column;
  }

  .success-actions {
    flex-direction: column;
  }
}
</style>
