import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useI18nStore = defineStore('i18n', () => {
  const currentLang = ref(localStorage.getItem('lang') || 'zh')
  
  const translations = {
    zh: {
      common: {
        confirm: '确认',
        cancel: '取消',
        save: '保存',
        delete: '删除',
        edit: '编辑',
        add: '添加',
        search: '搜索',
        loading: '加载中...',
        noData: '暂无数据',
        success: '操作成功',
        error: '操作失败',
        required: '此项为必填',
        back: '返回',
        next: '下一步',
        previous: '上一步',
        submit: '提交',
        reset: '重置',
        viewAll: '查看全部',
        seeMore: '查看更多',
        readMore: '了解更多'
      },
      nav: {
        home: '首页',
        pets: '领养中心',
        community: '社区',
        donation: '公益捐赠',
        activities: '活动中心',
        about: '关于我们'
      },
      auth: {
        login: '登录',
        register: '注册',
        logout: '退出登录',
        emailOrPhone: '邮箱/手机号/用户名',
        email: '邮箱',
        phone: '手机号',
        password: '密码',
        confirmPassword: '确认密码',
        username: '用户名',
        forgotPassword: '忘记密码？',
        noAccount: '没有账号？',
        hasAccount: '已有账号？',
        registerNow: '立即注册',
        loginNow: '立即登录',
        thirdPartyLogin: '第三方登录',
        wechat: '微信',
        qq: 'QQ',
        weibo: '微博'
      },
      pet: {
        title: '领养中心',
        searchPlaceholder: '搜索宠物名称、品种...',
        category: '分类',
        allCategories: '全部',
        status: '状态',
        available: '待领养',
        adopted: '已领养',
        pending: '审核中',
        gender: '性别',
        male: '公',
        female: '母',
        age: '年龄',
        puppy: '幼崽(1岁以下)',
        adult: '成年(1-7岁)',
        senior: '老年(7岁以上)',
        nearby: '附近',
        featured: '推荐',
        viewDetails: '查看详情',
        applyNow: '立即申请',
        adoptionRequirements: '领养要求',
        healthRecords: '健康档案',
        description: '简介',
        name: '姓名',
        breed: '品种',
        weight: '体重',
        color: '毛色',
        location: '所在位置',
        distance: '距离'
      },
      adoption: {
        title: '领养申请',
        myApplications: '我的申请',
        status: {
          pending: '待审核',
          underReview: '审核中',
          interviewScheduled: '预约家访',
          interviewCompleted: '家访完成',
          approved: '申请通过',
          rejected: '申请拒绝',
          contractSigned: '签订协议',
          completed: '已完成',
          cancelled: '已取消'
        },
        reason: '领养原因',
        livingSituation: '居住情况',
        hasPetExperience: '是否有养宠经验',
        yes: '是',
        no: '否',
        petExperienceDetails: '养宠经验详情',
        monthlyBudget: '每月预算(元)',
        hasFencedYard: '是否有围栏院子',
        workSchedule: '工作时间',
        emergencyContact: '紧急联系人',
        emergencyPhone: '紧急联系电话',
        proofDocuments: '证明材料',
        referenceName: '推荐人姓名',
        referencePhone: '推荐人电话',
        submitApplication: '提交申请',
        trackProgress: '跟踪进度',
        progress: {
          submit: '提交申请',
          review: '材料审核',
          interview: '预约家访',
          interviewComplete: '家访完成',
          approve: '申请通过',
          contract: '签订协议',
          complete: '完成领养'
        }
      },
      user: {
        profile: '个人中心',
        personalInfo: '个人信息',
        verification: '实名认证',
        changePassword: '修改密码',
        notifications: '消息中心',
        myPosts: '我的帖子',
        myDonations: '我的捐赠',
        settings: '设置',
        verificationStatus: {
          pending: '待审核',
          approved: '已认证',
          rejected: '已拒绝'
        },
        realName: '真实姓名',
        idCard: '身份证号',
        idCardFront: '身份证正面',
        idCardBack: '身份证反面',
        address: '居住地址',
        bio: '个人简介',
        oldPassword: '原密码',
        newPassword: '新密码',
        confirmNewPassword: '确认新密码'
      },
      community: {
        title: '社区',
        createPost: '发布帖子',
        allPosts: '全部帖子',
        adoptionStory: '领养故事',
        petCare: '养宠心得',
        help: '求助',
        share: '分享',
        hotTags: '热门标签',
        comment: '评论',
        reply: '回复',
        like: '点赞',
        views: '浏览',
        author: '作者',
        publishTime: '发布时间'
      },
      donation: {
        title: '公益捐赠',
        makeDonation: '我要捐赠',
        myDonations: '我的捐赠',
        campaigns: '捐赠项目',
        donationType: '捐赠类型',
        money: '金钱捐赠',
        item: '物品捐赠',
        amount: '捐赠金额',
        itemDescription: '物品描述',
        itemValue: '物品价值',
        donorName: '捐赠人姓名',
        donorEmail: '捐赠人邮箱',
        donorPhone: '捐赠人电话',
        message: '留言',
        anonymous: '匿名捐赠',
        targetAmount: '目标金额',
        raisedAmount: '已筹金额',
        progress: '进度'
      },
      activities: {
        title: '活动中心',
        upcoming: '即将开始',
        ongoing: '进行中',
        ended: '已结束',
        joinActivity: '参加活动',
        maxParticipants: '最大参与人数',
        participantCount: '已报名人数',
        location: '活动地点',
        startTime: '开始时间',
        endTime: '结束时间'
      },
      admin: {
        dashboard: '仪表盘',
        users: '用户管理',
        pets: '宠物管理',
        applications: '申请审核',
        verifications: '认证审核',
        reports: '数据报表',
        logs: '操作日志',
        statistics: '统计数据',
        totalUsers: '总用户数',
        activeUsers: '活跃用户',
        verifiedUsers: '已认证用户',
        totalPets: '总宠物数',
        availablePets: '待领养',
        adoptedPets: '已领养',
        totalApplications: '总申请数',
        pendingApplications: '待审核',
        totalDonations: '总捐赠额',
        totalDonors: '捐赠人数',
        review: '审核',
        approve: '通过',
        reject: '拒绝',
        remark: '备注'
      }
    },
    en: {
      common: {
        confirm: 'Confirm',
        cancel: 'Cancel',
        save: 'Save',
        delete: 'Delete',
        edit: 'Edit',
        add: 'Add',
        search: 'Search',
        loading: 'Loading...',
        noData: 'No data',
        success: 'Success',
        error: 'Error',
        required: 'Required',
        back: 'Back',
        next: 'Next',
        previous: 'Previous',
        submit: 'Submit',
        reset: 'Reset',
        viewAll: 'View All',
        seeMore: 'See More',
        readMore: 'Read More'
      },
      nav: {
        home: 'Home',
        pets: 'Adoption',
        community: 'Community',
        donation: 'Donation',
        activities: 'Activities',
        about: 'About Us'
      }
    },
    ja: {
      common: {
        confirm: '確認',
        cancel: 'キャンセル',
        save: '保存',
        delete: '削除',
        edit: '編集',
        add: '追加',
        search: '検索',
        loading: '読み込み中...',
        noData: 'データなし',
        success: '成功',
        error: 'エラー',
        required: '必須',
        back: '戻る',
        next: '次へ',
        previous: '前へ',
        submit: '送信',
        reset: 'リセット',
        viewAll: 'すべて表示',
        seeMore: 'もっと見る',
        readMore: '詳細を見る'
      },
      nav: {
        home: 'ホーム',
        pets: '里親募集',
        community: 'コミュニティ',
        donation: '寄付',
        activities: 'アクティビティ',
        about: '私たちについて'
      }
    }
  }
  
  const t = computed(() => (key) => {
    const keys = key.split('.')
    let result = translations[currentLang.value]
    
    for (const k of keys) {
      if (result && result[k] !== undefined) {
        result = result[k]
      } else {
        result = key
        break
      }
    }
    
    return result
  })
  
  const setLang = (lang) => {
    if (['zh', 'en', 'ja'].includes(lang)) {
      currentLang.value = lang
      localStorage.setItem('lang', lang)
    }
  }
  
  return {
    currentLang,
    translations,
    t,
    setLang
  }
})
