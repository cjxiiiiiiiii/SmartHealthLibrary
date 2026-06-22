"""
图书模型 — Book + TherapyBook（疗愈书单）
论文依据：阅读疗法三段式路径 → 阶段1：资源筹备
"""
from django.db import models
from django.conf import settings


class Book(models.Model):
    """图书馆藏书"""
    CATEGORY_CHOICES = [
        ('health',     '健康养生'),
        ('medical',    '医学典籍'),
        ('exercise',   '运动健身'),
        ('diet',       '饮食营养'),
        ('psych',      '心理健康'),
        ('literature', '文学艺术'),
        ('history',    '历史传记'),
        ('tech',       '科技科普'),
        ('other',      '其他'),
    ]

    title = models.CharField('书名', max_length=200, db_index=True)
    author = models.CharField('作者', max_length=100, db_index=True)
    isbn = models.CharField('ISBN', max_length=20, blank=True, default='')
    publisher = models.CharField('出版社', max_length=100, blank=True, default='')
    publish_year = models.IntegerField('出版年份', null=True, blank=True)
    category = models.CharField('分类', max_length=20, choices=CATEGORY_CHOICES, default='health')

    total_copies = models.PositiveIntegerField('总册数', default=1)
    available_copies = models.PositiveIntegerField('可借册数', default=1)

    cover_image = models.ImageField('封面', upload_to='book_covers/', blank=True)
    summary = models.TextField('简介', blank=True, default='')
    location = models.CharField('馆藏位置', max_length=50, blank=True, default='')

    # --- 疗愈标签（jieba分词自动+手动） ---
    therapy_tags = models.TextField('疗愈标签', blank=True, default='',
                                     help_text='JSON: ["焦虑舒缓","睡眠改善"]')
    therapy_score = models.FloatField('疗愈得分', default=0, db_index=True,
                                       help_text='jieba疗愈维度评分，高分优先推荐')
    is_therapy_book = models.BooleanField('是否疗愈书单', default=False, db_index=True,
                                           help_text='标记后可进入阅读疗法推荐')

    is_active = models.BooleanField('上架状态', default=True, db_index=True)
    created_at = models.DateTimeField('入库时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'book'
        verbose_name = '图书'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', '-created_at']),
            models.Index(fields=['is_active', 'available_copies']),
            models.Index(fields=['is_therapy_book', '-therapy_score']),
        ]

    def __str__(self):
        return f'{self.title} / {self.author}'

    @property
    def is_available(self):
        return self.available_copies > 0 and self.is_active


class TherapyBook(models.Model):
    """
    疗愈书单（阅读疗法专属 — 论文扩展表1）
    论文路径：资源筹备阶段 → 疗愈资源分类
    支持按疗愈维度、适用人群、难度等级分类
    """
    THERAPY_DIM_CHOICES = settings.THERAPY_DIMENSIONS

    DIFFICULTY_CHOICES = [
        ('easy',   '易读（大字版）'),
        ('medium', '中等'),
        ('hard',   '进阶'),
    ]

    book = models.OneToOneField(
        Book, on_delete=models.CASCADE,
        related_name='therapy_detail',
        verbose_name='关联图书'
    )

    # 疗愈维度
    primary_dimension = models.CharField(
        '主要疗愈维度', max_length=30,
        choices=THERAPY_DIM_CHOICES, db_index=True,
        help_text='焦虑舒缓 / 睡眠改善 / 怀旧疗愈 等'
    )
    secondary_dimensions = models.TextField(
        '辅助疗愈维度', blank=True, default='',
        help_text='JSON数组，多维度交叉标注'
    )

    # 适用人群（老年分层匹配）
    target_elderly_layers = models.TextField(
        '适用老年分层', blank=True, default='',
        help_text='JSON: ["young_elderly","chronic_disease"]'
    )
    target_gender = models.CharField(
        '适用性别', max_length=10, blank=True, default='',
        choices=[('', '不限'), ('M', '男性'), ('F', '女性')]
    )
    difficulty = models.CharField(
        '阅读难度', max_length=10, choices=DIFFICULTY_CHOICES, default='medium'
    )
    has_large_print = models.BooleanField('大字版', default=False,
                                           help_text='老年适老化：大字号版本')
    has_audio = models.BooleanField('有声版', default=False,
                                     help_text='老年适老化：听书版本')

    # 疗愈指引
    therapy_guide = models.TextField('疗愈阅读指引', blank=True, default='',
                                      help_text='馆员撰写的疗愈阅读建议')
    suggested_duration = models.PositiveIntegerField(
        '建议阅读时长(分钟)', default=30,
        help_text='每次阅读建议时长'
    )

    # 使用统计
    recommend_count = models.PositiveIntegerField('推荐次数', default=0)
    feedback_score = models.FloatField('反馈评分', default=0.0,
                                        help_text='读者疗愈反馈平均分')

    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'therapy_book'
        verbose_name = '疗愈书单'
        verbose_name_plural = verbose_name
        ordering = ['-recommend_count']
        indexes = [
            models.Index(fields=['primary_dimension', '-feedback_score']),
            models.Index(fields=['difficulty', 'has_large_print']),
        ]

    def __str__(self):
        return f'[疗愈] {self.book.title} ({self.get_primary_dimension_display()})'
