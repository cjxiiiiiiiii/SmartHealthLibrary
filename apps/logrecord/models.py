"""
行为日志模型 — BrowseLog
论文依据：解决论文短板3 → 疗愈长效性数据缺失
全场景埋点：区分普通浏览 vs 阅读疗愈浏览
支持：ECharts可视化、CSV学术导出、疗愈效果追踪
"""
from django.db import models
from django.conf import settings


class BrowseLog(models.Model):
    """
    全场景用户行为日志
    区分：普通浏览 / 阅读疗愈浏览
    """
    ACTION_CHOICES = [
        # --- 普通浏览 ---
        ('page_view',     '页面浏览'),
        ('book_view',     '图书详情查看'),
        ('article_read',  '文章阅读'),
        ('search',        '搜索'),
        # --- 借阅行为 ---
        ('borrow',        '借阅'),
        ('return',        '归还'),
        ('renew',         '续借'),
        # --- 阅读疗愈行为（论文核心） ---
        ('therapy_view',     '疗愈资源浏览'),
        ('therapy_borrow',   '疗愈图书借阅'),
        ('therapy_activity', '疗愈活动参与'),
        ('therapy_feedback', '疗愈反馈提交'),
        ('therapy_assess',   '疗愈心理测评'),
        # --- 其他 ---
        ('export',        '数据导出'),
        ('login',         '登录'),
    ]

    CONTENT_TYPES = [
        ('book', '图书'),
        ('article', '健康资讯'),
        ('therapy_book', '疗愈书单'),
        ('therapy_activity', '疗愈活动'),
        ('category', '分类页'),
        ('search', '搜索结果'),
        ('homepage', '首页'),
        ('other', '其他'),
    ]

    # ===== 用户标识 =====
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='browse_logs', verbose_name='用户'
    )
    session_key = models.CharField('会话Key', max_length=40, blank=True, default='', db_index=True)
    visitor_id = models.CharField('访客ID', max_length=64, blank=True, default='', db_index=True,
                                   help_text='匿名用户Cookie追踪')

    # ===== 请求信息 =====
    path = models.CharField('访问路径', max_length=500)
    full_url = models.CharField('完整URL', max_length=2000, blank=True, default='')
    method = models.CharField('请求方法', max_length=10, default='GET')
    referer = models.CharField('来源页面', max_length=2000, blank=True, default='')
    ip_address = models.GenericIPAddressField('IP地址', null=True, blank=True)
    user_agent = models.TextField('User-Agent', blank=True, default='')

    # ===== 用户特征快照 =====
    is_elderly_user = models.BooleanField('是否老年用户', default=False, db_index=True)
    elderly_layer_snapshot = models.CharField(
        '老年分层快照', max_length=20, blank=True, default='',
        help_text='记录行为时的老年分层状态'
    )
    device_type = models.CharField(
        '设备类型', max_length=20, blank=True, default='',
        choices=[('pc','电脑'),('mobile','手机'),('tablet','平板'),('other','其他')]
    )

    # ===== 内容追踪（论文核心：区分普通 vs 疗愈） =====
    action = models.CharField('行为类型', max_length=20, choices=ACTION_CHOICES,
                              default='page_view', db_index=True)
    content_type = models.CharField('内容类型', max_length=30, choices=CONTENT_TYPES,
                                    blank=True, default='', db_index=True)
    content_id = models.IntegerField('内容ID', null=True, blank=True)
    is_therapy_related = models.BooleanField(
        '是否疗愈相关', default=False, db_index=True,
        help_text='行为是否涉及阅读疗愈资源/活动'
    )

    # ===== 请求结果 =====
    status_code = models.IntegerField('响应状态码', null=True, blank=True)
    duration_ms = models.IntegerField('处理耗时(ms)', null=True, blank=True)
    reading_duration_sec = models.IntegerField('阅读时长(秒)', null=True, blank=True,
                                                help_text='前端心跳上报')

    # ===== 扩展数据 =====
    extra_data = models.JSONField('扩展数据', default=dict, blank=True)

    # ===== 时间（双重索引支持高效查询） =====
    timestamp = models.DateTimeField('访问时间', auto_now_add=True, db_index=True)
    date = models.DateField('访问日期', auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'browse_log'
        verbose_name = '行为日志'
        verbose_name_plural = verbose_name
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['date', '-timestamp']),
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['action', '-timestamp']),
            models.Index(fields=['is_therapy_related', 'date']),
            models.Index(fields=['is_elderly_user', 'is_therapy_related']),
            models.Index(fields=['content_type', 'content_id']),
        ]

    def __str__(self):
        user_label = self.user.username if self.user else self.visitor_id[:8]
        therapy = '[疗愈]' if self.is_therapy_related else ''
        return f'[{self.timestamp:%m-%d %H:%M}] {user_label} {therapy} {self.get_action_display()}'
