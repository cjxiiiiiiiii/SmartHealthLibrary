"""
借阅模型 — BorrowRecord
论文依据：获得感-资源可及维度 → 老年用户借阅优待
安全机制：Django事务锁防并发超借 + 异常自动回滚
"""
from datetime import date, timedelta
from django.db import models, transaction
from django.conf import settings
from apps.book.models import Book


class BorrowRecord(models.Model):
    """借阅记录（支持事务锁）"""
    STATUS_CHOICES = [
        ('borrowed', '借阅中'),
        ('returned', '已归还'),
        ('overdue',  '已逾期'),
        ('lost',     '遗失'),
        ('renewed',  '已续借'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='borrow_records',
        verbose_name='借阅人'
    )
    book = models.ForeignKey(
        'book.Book',
        on_delete=models.CASCADE,
        related_name='borrow_records',
        verbose_name='图书'
    )

    borrow_date = models.DateField('借阅日期', default=date.today, db_index=True)
    due_date = models.DateField('应还日期')
    return_date = models.DateField('实际归还日期', null=True, blank=True)
    renewed_date = models.DateField('续借日期', null=True, blank=True)

    status = models.CharField('状态', max_length=10, choices=STATUS_CHOICES,
                              default='borrowed', db_index=True)

    # --- 罚金（逾期每日0.5元） ---
    overdue_days = models.IntegerField('逾期天数', default=0)
    fine_amount = models.DecimalField('罚金(元)', max_digits=8, decimal_places=2,
                                       default=0.00)

    # --- 借阅类型 ---
    borrow_type = models.CharField(
        '借阅类型', max_length=20, default='normal',
        choices=[
            ('normal', '普通借阅'),
            ('elderly', '老年优待借阅'),     # 45天借期
            ('therapy', '疗愈推荐借阅'),      # 从疗愈书单推荐
            ('renewal', '续借'),
        ],
        help_text='区分普通/老年/疗愈借阅，用于行为分析'
    )

    remark = models.CharField('备注', max_length=200, blank=True, default='')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'borrow_record'
        verbose_name = '借阅记录'
        verbose_name_plural = verbose_name
        ordering = ['-borrow_date']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['book', '-borrow_date']),
            models.Index(fields=['status', 'due_date']),
            models.Index(fields=['borrow_type', '-borrow_date']),
        ]

    def __str__(self):
        return f'{self.user.username} -> {self.book.title} [{self.get_status_display()}]'

    # ==================== 核心借阅事务（防并发） ====================

    @classmethod
    @transaction.atomic
    def borrow_book(cls, user, book, borrow_type='normal'):
        """
        借书（事务锁 + 原子库存扣减）
        - select_for_update() 行级锁防止并发超借
        - 异常自动回滚
        - 老年用户自动享受45天借期
        """
        # 行级锁：锁定图书记录防止并发
        locked_book = Book.objects.select_for_update().get(pk=book.pk)

        if locked_book.available_copies <= 0:
            raise ValueError(f'《{locked_book.title}》暂无可借副本')
        if not locked_book.is_active:
            raise ValueError(f'《{locked_book.title}》已下架')

        # 检查用户借阅上限
        active_borrows = cls.objects.filter(
            user=user, status__in=['borrowed', 'overdue']
        ).count()
        max_borrow = user.max_borrow_count
        if active_borrows >= max_borrow:
            raise ValueError(f'借阅已达上限（最多{max_borrow}本）')

        # 扣减库存
        locked_book.available_copies -= 1
        locked_book.save(update_fields=['available_copies'])

        # 确定借阅类型和借期
        actual_type = borrow_type
        if user.is_elderly and borrow_type == 'normal':
            actual_type = 'elderly'
        borrow_days = user.borrow_days

        record = cls.objects.create(
            user=user,
            book=book,
            borrow_date=date.today(),
            due_date=date.today() + timedelta(days=borrow_days),
            status='borrowed',
            borrow_type=actual_type,
        )
        return record

    @classmethod
    @transaction.atomic
    def return_book(cls, record_id, user=None):
        """
        还书（事务锁 + 罚金自动计算）
        - 恢复库存
        - 计算逾期天数和罚金
        """
        record = cls.objects.select_for_update().get(pk=record_id)

        if record.status in ('returned', 'lost'):
            raise ValueError('该书已归还或已登记遗失')

        # 恢复库存
        book = record.book
        Book.objects.filter(pk=book.pk).update(
            available_copies=models.F('available_copies') + 1
        )

        record.return_date = date.today()
        record.status = 'returned'

        # 罚金计算
        if record.return_date > record.due_date:
            record.overdue_days = (record.return_date - record.due_date).days
            record.fine_amount = record.overdue_days * settings.DAILY_FINE_RATE
        else:
            record.overdue_days = 0
            record.fine_amount = 0

        record.save()
        return record

    @classmethod
    def batch_check_overdue(cls):
        """批量标记逾期（定时任务调用）"""
        count = cls.objects.filter(
            status='borrowed',
            due_date__lt=date.today()
        ).update(status='overdue')
        return count

    @property
    def is_elderly_borrow(self):
        """是否老年优待借阅"""
        return self.borrow_type == 'elderly'
