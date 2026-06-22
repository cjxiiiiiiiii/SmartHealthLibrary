"""
用户模型 — 自定义User + 老年分层标签
论文依据：
  - 刘一鸣老年服务获得感四维理论：身份认同、资源可及、社会参与、情感慰藉
  - 解决论文短板1：老年群体细分不足
    → 低龄/高龄/超高龄 + 独居/慢病/失能/农村 多维分层
"""
from datetime import date, timedelta
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.conf import settings


class UserManager(BaseUserManager):
    """自定义用户管理器"""

    def create_user(self, username, password=None, **extra):
        if not username:
            raise ValueError('用户名不能为空')
        user = self.model(username=username, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        extra.setdefault('role', 'super_admin')
        return self.create_user(username, password, **extra)


class User(AbstractUser):
    """
    系统用户 — 重写save()实现老年分层自动标记
    三级权限：超级管理员(super_admin) / 普通馆员(librarian) / 读者(reader)
    """
    ROLE_CHOICES = [
        ('super_admin', '超级管理员'),
        ('librarian',   '普通馆员'),
        ('reader',      '读者'),
    ]
    GENDER_CHOICES = [
        ('M', '男'), ('F', '女'), ('U', '未知'),
    ]

    # ===== 基础信息 =====
    role = models.CharField('角色', max_length=20, choices=ROLE_CHOICES,
                            default='reader', db_index=True)
    phone = models.CharField('手机号', max_length=11, blank=True, default='')
    birthday = models.DateField('出生日期', null=True, blank=True)
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES, default='U')
    address = models.CharField('地址', max_length=200, blank=True, default='')
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True)

    # ===== 老年分层标签（论文核心：群体细分） =====
    is_elderly = models.BooleanField('是否老年用户', default=False, db_index=True,
                                      help_text='≥60岁自动标记')
    elderly_layer = models.CharField(
        '老年年龄段', max_length=20, blank=True, default='',
        choices=settings.ELDERLY_LAYER_CHOICES,
        help_text='低龄(60-69)/高龄(70-79)/超高龄(80+)'
    )
    elderly_special_tags = models.TextField(
        '特殊群体标签', blank=True, default='',
        help_text='JSON数组: ["living_alone","chronic_disease","disabled","rural"]'
    )
    elderly_tagged_at = models.DateTimeField('老年标记时间', null=True, blank=True)

    # ===== 获得感四维指标（刘一鸣理论，初始NULL，行为累积更新） =====
    # 身份认同：是否主动使用老年服务
    identity_score = models.FloatField('身份认同指数', default=0.0)
    # 资源可及：借阅次数 + 活动参与次数
    access_score = models.FloatField('资源可及指数', default=0.0)
    # 社会参与：参与活动、评论互动
    participation_score = models.FloatField('社会参与指数', default=0.0)
    # 情感慰藉：疗愈活动反馈、情绪改善
    comfort_score = models.FloatField('情感慰藉指数', default=0.0)

    # ===== 阅读偏好（用于个性化推荐） =====
    prefer_categories = models.TextField('偏好图书分类', blank=True, default='',
                                          help_text='JSON数组')
    prefer_therapy_dimensions = models.TextField('偏好疗愈维度', blank=True, default='',
                                                  help_text='JSON数组: anxiety_relief等')

    # ===== 时间戳 =====
    created_at = models.DateTimeField('注册时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'sys_user'
        verbose_name = '系统用户'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['is_elderly', 'elderly_layer']),
            models.Index(fields=['role', 'is_elderly']),
        ]

    def __str__(self):
        elder = f'[老年-{self.get_elderly_layer_display()}]' if self.is_elderly else ''
        return f'{self.username} {elder}'

    # ==================== 老年分层自动计算 ====================

    @property
    def age(self) -> int | None:
        """实时计算年龄"""
        if not self.birthday:
            return None
        today = date.today()
        return (today.year - self.birthday.year
                - ((today.month, today.day) < (self.birthday.month, self.birthday.day)))

    def compute_elderly_layer(self):
        """
        根据年龄自动判定老年分层
        论文划分：60-69低龄 / 70-79高龄 / 80+超高龄
        """
        if self.age is None or self.age < settings.ELDERLY_AGE_THRESHOLD:
            return None
        if 60 <= self.age <= 69:
            return 'young_elderly'
        elif 70 <= self.age <= 79:
            return 'old_elderly'
        else:
            return 'oldest_elderly'

    def refresh_elderly_status(self, commit=True):
        """
        自动刷新老年状态和分层标签
        所有修改birthday的地方都应调用此方法
        """
        should_be_elderly = self.age is not None and self.age >= settings.ELDERLY_AGE_THRESHOLD
        layer = self.compute_elderly_layer()

        changed = False
        if self.is_elderly != should_be_elderly:
            self.is_elderly = should_be_elderly
            self.elderly_tagged_at = date.today() if should_be_elderly else None
            changed = True

        new_layer = layer or ''
        if self.elderly_layer != new_layer:
            self.elderly_layer = new_layer
            changed = True

        if changed and commit:
            self.save(update_fields=['is_elderly', 'elderly_layer', 'elderly_tagged_at'])
        return changed

    def save(self, *args, **kwargs):
        """保存前自动刷新老年分层（论文核心逻辑）"""
        if self.pk is not None or self.birthday:
            self.refresh_elderly_status(commit=False)
        super().save(*args, **kwargs)

    # ==================== 权限判断辅助 ====================

    @property
    def is_super_admin(self):
        return self.role == 'super_admin'

    @property
    def is_librarian(self):
        return self.role in ('super_admin', 'librarian')

    @property
    def max_borrow_count(self):
        """老年用户享有更高借阅配额（获得感-资源可及）"""
        return settings.ELDERLY_MAX_BORROW_BOOKS if self.is_elderly else settings.MAX_BORROW_BOOKS

    @property
    def borrow_days(self):
        """老年用户享有更长借期（获得感-资源可及）"""
        return settings.ELDERLY_BORROW_DAYS if self.is_elderly else settings.DEFAULT_BORROW_DAYS
