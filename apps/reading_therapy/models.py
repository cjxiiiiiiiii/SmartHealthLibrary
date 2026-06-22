"""
阅读疗法专属模型 — 4张扩展表
论文依据：阅读疗法三段式应用路径 →
  阶段1：资源筹备（TherapyBook已在book/models.py）
  阶段2：疗愈活动开展（TherapyActivity + UserActivityJoin）
  阶段3：疗愈效果反馈（TherapyEvaluation 心理测评闭环）
解决论文短板2：阅读疗法应用路径模糊
解决论文短板3：疗愈长效性数据缺失
"""
from django.db import models
from django.conf import settings


class TherapyActivity(models.Model):
    """
    疗愈活动（论文扩展表2）
    论文路径：阶段2 → 疗愈活动开展
    活动类型：读书会、怀旧分享、正念阅读、音乐疗愈、艺术创作等
    """
    ACTIVITY_TYPES = [
        ('reading_group', '读书分享会'),
        ('nostalgia_share', '怀旧故事分享'),
        ('mindful_reading', '正念阅读'),
        ('music_healing', '音乐疗愈'),
        ('art_create', '艺术创作'),
        ('nature_walk', '自然疗愈徒步'),
        ('life_review', '生命回顾工作坊'),
        ('other', '其他'),
    ]

    STATUS_CHOICES = [
        ('draft',     '草稿'),
        ('published', '已发布'),
        ('ongoing',   '进行中'),
        ('finished',  '已结束'),
        ('cancelled', '已取消'),
    ]

    title = models.CharField('活动名称', max_length=200)
    activity_type = models.CharField(
        '活动类型', max_length=30, choices=ACTIVITY_TYPES, db_index=True
    )
    description = models.TextField('活动描述')
    detailed_plan = models.TextField('详细方案', blank=True, default='',
                                      help_text='活动流程、所需材料、人员安排')

    # 活动信息
    location = models.CharField('活动地点', max_length=200)
    max_participants = models.PositiveIntegerField('最大参与人数', default=20)
    current_participants = models.PositiveIntegerField('当前报名人数', default=0)
    start_time = models.DateTimeField('开始时间', db_index=True)
    end_time = models.DateTimeField('结束时间')

    # 主持馆员
    host = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hosted_activities',
        verbose_name='主持馆员'
    )

    # 关联疗愈维度
    therapy_dimension = models.CharField(
        '主要疗愈维度', max_length=30,
        choices=settings.THERAPY_DIMENSIONS, db_index=True
    )
    # 关联推荐书单
    recommended_books = models.ManyToManyField(
        'book.TherapyBook', blank=True,
        related_name='activities',
        verbose_name='推荐疗愈书单'
    )

    # 目标老年分层
    target_elderly_layers = models.TextField(
        '目标老年群体', blank=True, default='',
        help_text='JSON: ["young_elderly","living_alone"]'
    )

    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES,
                              default='draft', db_index=True)
    cover_image = models.ImageField('活动封面', upload_to='activities/', blank=True)

    # --- 疗愈效果预期指标 ---
    expected_anxiety_relief = models.FloatField('预期焦虑舒缓效果', default=0.0,
                                                 help_text='0-10预估评分')
    expected_sleep_improvement = models.FloatField('预期睡眠改善效果', default=0.0)
    expected_social_engagement = models.FloatField('预期社交参与提升', default=0.0)

    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'therapy_activity'
        verbose_name = '疗愈活动'
        verbose_name_plural = verbose_name
        ordering = ['-start_time']
        indexes = [
            models.Index(fields=['activity_type', 'status']),
            models.Index(fields=['status', 'start_time']),
            models.Index(fields=['therapy_dimension']),
        ]

    def __str__(self):
        return f'[{self.get_activity_type_display()}] {self.title}'

    @property
    def is_full(self):
        return self.current_participants >= self.max_participants

    @property
    def available_slots(self):
        return max(0, self.max_participants - self.current_participants)


class UserActivityJoin(models.Model):
    """
    用户活动参与记录（论文扩展表3）
    论文路径：阶段2 → 活动参与追踪
    记录用户参与每次疗愈活动的详细信息
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='activity_joins', verbose_name='参与用户'
    )
    activity = models.ForeignKey(
        TherapyActivity, on_delete=models.CASCADE,
        related_name='participants', verbose_name='参与活动'
    )

    # 参与状态
    JOIN_STATUS = [
        ('registered', '已报名'),
        ('attended', '已参加'),
        ('absent', '缺席'),
        ('cancelled', '已取消'),
    ]
    join_status = models.CharField('参与状态', max_length=15, choices=JOIN_STATUS,
                                   default='registered', db_index=True)

    # 参与前状态记录
    pre_mood_score = models.FloatField('参与前情绪评分', null=True, blank=True,
                                        help_text='1-10自评，活动前填写')
    pre_sleep_quality = models.FloatField('参与前睡眠质量', null=True, blank=True,
                                           help_text='1-10自评')
    pre_anxiety_level = models.FloatField('参与前焦虑水平', null=True, blank=True,
                                           help_text='1-10自评（分数越高越焦虑）')

    # 参与后即时反馈
    post_mood_score = models.FloatField('参与后情绪评分', null=True, blank=True)
    post_immediate_feedback = models.TextField('即时感受', blank=True, default='')

    # 参与时是否阅读了推荐疗愈书单
    did_therapy_reading = models.BooleanField('是否进行疗愈阅读', default=False)
    therapy_book = models.ForeignKey(
        'book.TherapyBook', on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name='阅读的疗愈图书'
    )

    registered_at = models.DateTimeField('报名时间', auto_now_add=True)
    attended_at = models.DateTimeField('参加时间', null=True, blank=True)

    class Meta:
        db_table = 'user_activity_join'
        verbose_name = '活动参与记录'
        verbose_name_plural = verbose_name
        unique_together = [('user', 'activity')]  # 同一用户同一活动只能报名一次
        ordering = ['-registered_at']

    def __str__(self):
        return f'{self.user.username} -> {self.activity.title}'


class TherapyEvaluation(models.Model):
    """
    疗愈效果评估（论文扩展表4）
    论文路径：阶段3 → 疗愈效果反馈闭环
    长期追踪：活动前评测 → 活动后即时评测 → 1周/1月/3月回访问卷
    解决论文短板3：疗愈长效性数据缺失
    """
    EVAL_TIMING = [
        ('pre_test',    '活动前评测'),
        ('post_test',   '活动后即时评测'),
        ('week1_follow', '1周回访'),
        ('month1_follow', '1月回访'),
        ('month3_follow', '3月回访'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='therapy_evaluations', verbose_name='评测用户'
    )
    activity_join = models.ForeignKey(
        UserActivityJoin, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='evaluations',
        verbose_name='关联活动参与'
    )
    eval_timing = models.CharField(
        '评测时机', max_length=20, choices=EVAL_TIMING,
        db_index=True, help_text='活动前/后/1周/1月/3月'
    )

    # ===== 标准化心理测评量表简化版 =====
    # 焦虑自评（1-10）
    anxiety_score = models.FloatField('焦虑评分', null=True, blank=True,
                                       help_text='1=完全不焦虑，10=极度焦虑')
    # 睡眠质量（1-10）
    sleep_quality_score = models.FloatField('睡眠质量评分', null=True, blank=True,
                                             help_text='1=极差，10=极好')
    # 孤独感（1-10）
    loneliness_score = models.FloatField('孤独感评分', null=True, blank=True,
                                          help_text='1=完全不孤独，10=极度孤独')
    # 生活满意度（1-10）
    life_satisfaction_score = models.FloatField('生活满意度评分', null=True, blank=True,
                                                 help_text='1=极不满意，10=非常满意')
    # 社会参与意愿（1-10）
    social_engagement_score = models.FloatField('社会参与意愿评分', null=True, blank=True)

    # 开放性问题
    open_feedback = models.TextField('开放式反馈', blank=True, default='',
                                      help_text='参与者自由描述感受和建议')

    # 馆员评定
    librarian_notes = models.TextField('馆员观察笔记', blank=True, default='',
                                        help_text='主持馆员对参与者状态的观察记录')
    librarian_assessment = models.FloatField('馆员综合评定', null=True, blank=True,
                                              help_text='1-10馆员评分')

    # 疗愈效果综合指标（自动计算）
    overall_improvement = models.FloatField(
        '综合改善指数', default=0.0,
        help_text='与活动前评测对比自动计算的正向改善'
    )

    created_at = models.DateTimeField('评测时间', auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'therapy_evaluation'
        verbose_name = '疗愈效果评估'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'eval_timing']),
            models.Index(fields=['activity_join', 'eval_timing']),
        ]

    def __str__(self):
        return f'{self.user.username} [{self.get_eval_timing_display()}] 焦虑:{self.anxiety_score}'

    def compute_improvement(self, pre_eval=None):
        """
        计算与活动前评测对比的综合改善指数
        如果提供了pre_eval，对比计算；否则返回0
        """
        if not pre_eval:
            return 0.0

        improvements = []
        if self.anxiety_score is not None and pre_eval.anxiety_score is not None:
            # 焦虑下降 = 改善
            improvements.append((pre_eval.anxiety_score - self.anxiety_score) / max(pre_eval.anxiety_score, 1))
        if self.sleep_quality_score is not None and pre_eval.sleep_quality_score is not None:
            improvements.append((self.sleep_quality_score - pre_eval.sleep_quality_score) / 10)
        if self.loneliness_score is not None and pre_eval.loneliness_score is not None:
            improvements.append((pre_eval.loneliness_score - self.loneliness_score) / max(pre_eval.loneliness_score, 1))
        if self.life_satisfaction_score is not None and pre_eval.life_satisfaction_score is not None:
            improvements.append((self.life_satisfaction_score - pre_eval.life_satisfaction_score) / 10)

        if improvements:
            return round(sum(improvements) / len(improvements) * 100, 2)
        return 0.0
