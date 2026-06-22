"""
=====================================================================
智慧健康图书管理系统 - 全局配置文件
论文依据：阅读疗法在公共图书馆老年人服务中的应用路径研究
理论框架：刘一鸣老年服务获得感四维理论 + 阅读疗法三段式应用路径
技术栈：Python3.9 + Django4.2 LTS + MySQL8.0 + Bootstrap5 + ECharts5
=====================================================================
"""
import os
from pathlib import Path

# ==================== 项目根路径 ====================
BASE_DIR = Path(__file__).resolve().parent.parent

# ==================== 安全密钥 ====================
SECRET_KEY = 'django-insecure-health-lib-2024-reading-therapy-elderly-key'

# 调试模式（生产环境关闭）
DEBUG = True
ALLOWED_HOSTS = ['*']

# ==================== 应用注册（严格6个APP） ====================
INSTALLED_APPS = [
    # Django原生
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # ===== 6个业务应用 =====
    'apps.user',                # 用户管理 + 老年分层标签
    'apps.book',                # 图书管理 + 疗愈书单
    'apps.borrow',              # 借阅管理 + 事务锁 + 罚金
    'apps.health',              # 健康资讯 + 爬虫 + jieba分词
    'apps.logrecord',           # 行为日志 + 埋点追踪
    'apps.reading_therapy',     # 阅读疗法专属（核心模块）
]

# ==================== 中间件 ====================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # --- 自定义中间件 ---
    'apps.user.middleware.ElderlyModeMiddleware',     # 老年模式Cookie自动检测
    'apps.logrecord.middleware.BehaviorLogMiddleware', # 全场景行为埋点
]

ROOT_URLCONF = 'config.urls'

# ==================== 双模板机制 ====================
# templates: 常规模板 | templatesold: 老年适老化模板
# 中间件自动识别老年用户，切换模板目录顺序
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_DIR / 'templates',
            BASE_DIR / 'templatesold',     # 老年适老化模板
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # --- 全局上下文：逾期提醒、老年模式、分层标签 ---
                'apps.user.context_processors.overdue_alert_context',
                'apps.user.context_processors.elderly_context',
                'apps.user.context_processors.user_layer_context',
                # --- 全局上下文：疗愈资源统计 ---
                'apps.reading_therapy.context_processors.therapy_overview',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# ==================== 数据库配置（开发环境SQLite，生产切换MySQL） ====================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
        'OPTIONS': {
            'timeout': 20,
        },
    }
}
# MySQL配置（生产部署时取消注释，注释上面SQLite配置）
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.mysql',
#         'NAME': 'health_library_db',
#         'USER': 'root',
#         'PASSWORD': '123456',
#         'HOST': '127.0.0.1',
#         'PORT': '3306',
#         'OPTIONS': {
#             'charset': 'utf8mb4',
#             'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
#         },
#         'CONN_MAX_AGE': 600,
#     }
# }

# ==================== 用户模型 ====================
AUTH_USER_MODEL = 'user.User'  # 自定义User模型（包含老年分层标签）

# ==================== 密码验证 ====================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 6}},
]

# ==================== 国际化 ====================
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_L10N = True
USE_TZ = True

# ==================== 静态文件 & 媒体文件 ====================
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==================== 全局业务常量（紧扣论文） ====================
# 老年相关
ELDERLY_AGE_THRESHOLD = 60          # 老年年龄阈值（论文定义：≥60岁）
ELDERLY_LAYER_CHOICES = [           # 老年分层标签（刘一鸣获得感理论）
    ('young_elderly', '低龄老人(60-69)'),
    ('old_elderly',   '高龄老人(70-79)'),
    ('oldest_elderly','超高龄老人(80+)'),
]
ELDERLY_SPECIAL_TAGS = [            # 特殊群体标签
    ('living_alone', '独居老人'),
    ('chronic_disease', '慢病老人'),
    ('disabled', '失能/半失能老人'),
    ('rural', '农村老人'),
]

# 阅读疗法相关（三段式路径）
THERAPY_STAGES = [
    ('stage1_resource',  '资源筹备阶段'),   # 疗愈书单、空间布置、人员培训
    ('stage2_activity',  '疗愈活动开展'),   # 读书会、怀旧分享、正念阅读
    ('stage3_feedback',  '疗愈效果反馈'),   # 心理测评、行为追踪、长效回访
]

# 疗愈维度（jieba分词标签）
THERAPY_DIMENSIONS = [
    ('anxiety_relief',    '焦虑舒缓'),
    ('sleep_improvement', '睡眠改善'),
    ('nostalgia_therapy', '怀旧疗愈'),
    ('music_healing',     '音乐疗愈'),
    ('art_healing',       '艺术疗愈'),
    ('nature_healing',    '自然疗愈'),
    ('social_healing',    '社交疗愈'),
    ('reading_healing',   '阅读疗愈'),
]

# 借阅相关
DEFAULT_BORROW_DAYS = 30            # 普通用户借阅天数
ELDERLY_BORROW_DAYS = 45            # 老年用户优待借期（+15天）
DAILY_FINE_RATE = 0.5               # 逾期罚金：0.5元/天
MAX_BORROW_BOOKS = 5                # 最大同时借阅本数
ELDERLY_MAX_BORROW_BOOKS = 8        # 老年用户最大借阅本数

# Cookie
ELDERLY_MODE_COOKIE_NAME = 'elderly_mode'
ELDERLY_MODE_COOKIE_AGE = 60 * 60 * 24 * 365  # 1年有效期

# 分页
PAGE_SIZE = 20

# 爬虫
CRAWLER_USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
CRAWLER_TIMEOUT = 15
CRAWLER_DELAY_MIN = 1.0
CRAWLER_DELAY_MAX = 3.0

# ==================== 日志配置（行为埋点） ====================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'behavior': {
            'format': '[{levelname}] {asctime} | user:{user} | action:{action} | content:{content_type}:{content_id} | ip:{ip}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
        },
        'behavior_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'behavior.log',
            'maxBytes': 50 * 1024 * 1024,
            'backupCount': 10,
        },
    },
    'loggers': {
        'behavior': {
            'handlers': ['console', 'behavior_file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# ==================== 权限常量 ====================
ROLE_SUPER_ADMIN = 'super_admin'     # 超级管理员
ROLE_LIBRARIAN = 'librarian'         # 普通馆员
ROLE_READER = 'reader'               # 读者

# ==================== Session ====================
SESSION_COOKIE_AGE = 60 * 60 * 24    # 24小时
SESSION_SAVE_EVERY_REQUEST = True
