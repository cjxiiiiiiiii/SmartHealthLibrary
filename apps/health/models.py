"""
健康资讯模型 — HealthCategory + HealthArticle
论文依据：阅读疗法阶段1 → 疗愈资源筹备（康养资讯库）
jieba分词自动疗愈标签，过滤营销谣言
"""
from django.db import models
from django.conf import settings


class HealthCategory(models.Model):
    """健康资讯分类"""
    name = models.CharField('分类名称', max_length=50, unique=True)
    description = models.CharField('描述', max_length=200, blank=True, default='')
    icon = models.CharField('图标', max_length=10, blank=True, default='')
    sort_order = models.IntegerField('排序', default=0)

    # 老年重点分类标记
    is_elderly_featured = models.BooleanField(
        '老年重点推荐', default=False,
        help_text='标记后优先推送给老年用户（分众推荐）'
    )

    class Meta:
        db_table = 'health_category'
        verbose_name = '健康资讯分类'
        verbose_name_plural = verbose_name
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name


class HealthArticle(models.Model):
    """健康资讯文章"""
    TARGET_CHOICES = [
        ('all',     '全部用户'),
        ('elderly', '老年用户'),
        ('family',  '家属关怀'),
    ]

    title = models.CharField('标题', max_length=200, db_index=True)
    content = models.TextField('正文内容')
    summary = models.CharField('摘要', max_length=500, blank=True, default='')

    category = models.ForeignKey(
        HealthCategory, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='articles', verbose_name='分类'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='health_articles', verbose_name='作者'
    )

    cover_image = models.ImageField('封面图', upload_to='health_articles/', blank=True)
    source = models.CharField('来源', max_length=100, blank=True, default='本站原创')
    source_url = models.URLField('来源链接', blank=True, default='')

    # 目标人群
    target_audience = models.CharField(
        '目标人群', max_length=10, choices=TARGET_CHOICES,
        default='all', db_index=True
    )
    is_featured = models.BooleanField('首页推荐', default=False, db_index=True)
    is_published = models.BooleanField('已发布', default=True, db_index=True)

    # 阅读量
    view_count = models.PositiveIntegerField('阅读量', default=0)
    like_count = models.PositiveIntegerField('点赞数', default=0)

    # --- 老年适老化标记 ---
    large_font_friendly = models.BooleanField(
        '大字版适配', default=False,
        help_text='是否已适配大字号版本，老年模板优先展示'
    )

    # --- jieba疗愈标签（替代单一健康关键词） ---
    therapy_tags = models.TextField(
        '疗愈维度标签', blank=True, default='',
        help_text='jieba自动分析: ["焦虑舒缓","睡眠改善","怀旧疗愈"]'
    )
    therapy_score = models.FloatField(
        '疗愈得分', default=0, db_index=True,
        help_text='jieba综合疗愈评分，高分优先推荐给相关老年群体'
    )
    is_marketing = models.BooleanField(
        '营销/谣言标记', default=False, db_index=True,
        help_text='jieba识别营销话术伪科学内容后标记'
    )

    published_at = models.DateTimeField('发布时间', auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'health_article'
        verbose_name = '健康资讯'
        verbose_name_plural = verbose_name
        ordering = ['-is_featured', '-published_at']
        indexes = [
            models.Index(fields=['target_audience', '-published_at']),
            models.Index(fields=['is_published', '-published_at']),
            models.Index(fields=['therapy_score', '-published_at']),
            models.Index(fields=['is_marketing']),
        ]

    def __str__(self):
        return self.title

    def increment_view(self):
        """原子增加阅读量"""
        HealthArticle.objects.filter(pk=self.pk).update(
            view_count=models.F('view_count') + 1
        )
