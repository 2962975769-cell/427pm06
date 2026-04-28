<template>
  <footer class="app-footer">
    <div class="footer-container">
      <div class="footer-content">
        <div class="footer-section brand-section">
          <div class="logo">
            <el-icon class="logo-icon"><PawPrint /></el-icon>
            <span class="logo-text">爱心领养</span>
          </div>
          <p class="brand-desc">
            让每一个生命都有一个温暖的家。我们致力于为流浪动物寻找爱心家庭，
            帮助它们开启新的生活。
          </p>
          <div class="social-links">
            <a href="#" class="social-link">
              <el-icon><ChatDotRound /></el-icon>
            </a>
            <a href="#" class="social-link">
              <el-icon><Picture /></el-icon>
            </a>
            <a href="#" class="social-link">
              <el-icon><VideoCamera /></el-icon>
            </a>
            <a href="#" class="social-link">
              <el-icon><Share /></el-icon>
            </a>
          </div>
        </div>

        <div class="footer-section">
          <h4 class="section-title">快速链接</h4>
          <ul class="section-links">
            <li><router-link to="/pets">领养中心</router-link></li>
            <li><router-link to="/community">社区互动</router-link></li>
            <li><router-link to="/donation">公益捐赠</router-link></li>
            <li><router-link to="/activities">活动中心</router-link></li>
          </ul>
        </div>

        <div class="footer-section">
          <h4 class="section-title">帮助中心</h4>
          <ul class="section-links">
            <li><a href="#">领养指南</a></li>
            <li><a href="#">常见问题</a></li>
            <li><a href="#">领养协议</a></li>
            <li><a href="#">联系我们</a></li>
          </ul>
        </div>

        <div class="footer-section contact-section">
          <h4 class="section-title">联系我们</h4>
          <ul class="contact-info">
            <li>
              <el-icon><Location /></el-icon>
              <span>北京市朝阳区爱心路88号</span>
            </li>
            <li>
              <el-icon><Phone /></el-icon>
              <span>400-888-8888</span>
            </li>
            <li>
              <el-icon><Message /></el-icon>
              <span>contact@petadoption.com</span>
            </li>
            <li>
              <el-icon><Timer /></el-icon>
              <span>工作日 9:00 - 18:00</span>
            </li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <div class="bottom-content">
          <p class="copyright">
            © 2024 爱心领养宠物平台. All Rights Reserved.
          </p>
          <div class="legal-links">
            <a href="#">隐私政策</a>
            <a href="#">使用条款</a>
            <a href="#">网站地图</a>
          </div>
        </div>
      </div>
    </div>
  </footer>
</template>

<script setup>
</script>

<style lang="scss" scoped>
.app-footer {
  background: #1f2937;
  color: #9ca3af;
}

.footer-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.footer-content {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr 1.5fr;
  gap: 40px;
  padding: 60px 0;
  border-bottom: 1px solid #374151;
}

.footer-section {
  .section-title {
    font-size: 16px;
    font-weight: 600;
    color: white;
    margin-bottom: 20px;
  }

  .section-links {
    list-style: none;
    padding: 0;
    margin: 0;

    li {
      margin-bottom: 12px;

      a,
      router-link {
        color: #9ca3af;
        text-decoration: none;
        font-size: 14px;
        transition: color 0.3s ease;

        &:hover {
          color: #667eea;
        }
      }
    }
  }
}

.brand-section {
  .logo {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 16px;

    .logo-icon {
      font-size: 32px;
      color: #667eea;
    }

    .logo-text {
      font-size: 22px;
      font-weight: 700;
      color: white;
    }
  }

  .brand-desc {
    font-size: 14px;
    line-height: 1.8;
    margin-bottom: 20px;
  }
}

.social-links {
  display: flex;
  gap: 12px;

  .social-link {
    width: 40px;
    height: 40px;
    background: #374151;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #9ca3af;
    text-decoration: none;
    transition: all 0.3s ease;

    .el-icon {
      font-size: 18px;
    }

    &:hover {
      background: #667eea;
      color: white;
    }
  }
}

.contact-section {
  .contact-info {
    list-style: none;
    padding: 0;
    margin: 0;

    li {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      margin-bottom: 16px;
      font-size: 14px;
      line-height: 1.6;

      .el-icon {
        font-size: 16px;
        color: #667eea;
        margin-top: 2px;
        flex-shrink: 0;
      }
    }
  }
}

.footer-bottom {
  padding: 24px 0;
}

.bottom-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.copyright {
  font-size: 14px;
  margin: 0;
}

.legal-links {
  display: flex;
  gap: 24px;

  a {
    color: #9ca3af;
    text-decoration: none;
    font-size: 14px;
    transition: color 0.3s ease;

    &:hover {
      color: #667eea;
    }
  }
}

@media (max-width: 768px) {
  .footer-content {
    grid-template-columns: 1fr 1fr;
    gap: 30px;
  }

  .brand-section {
    grid-column: span 2;
  }

  .bottom-content {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }
}
</style>
