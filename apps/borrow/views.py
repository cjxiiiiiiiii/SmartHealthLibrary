"""
借阅模块视图 — 事务借阅 / 还书 / 续借 / 罚金 / 逾期检查
安全机制：select_for_update() 行级锁 + 异常自动回滚
"""
from datetime import date
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import Count, Sum, Q
from django.conf import settings

from .models import BorrowRecord
from apps.book.models import Book


# ==================== 借书（事务锁） ====================

@login_required(login_url='/login/')
@require_POST
def borrow_book_api(request):
    """
    借书 — 事务锁防并发超借
    - select_for_update() 行级锁
    - 库存原子扣减
    - 检查用户借阅上限
    - 老年用户自动享受45天借期 + 更高上限
    """
    user = request.user
    book_id = request.POST.get('book_id')

    if not book_id:
        return JsonResponse({'error': '缺少book_id'}, status=400)

    try:
        book = Book.objects.get(pk=book_id)
    except Book.DoesNotExist:
        return JsonResponse({'error': '图书不存在'}, status=404)

    try:
        record = BorrowRecord.borrow_book(user, book)
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'借阅失败: {e}'}, status=500)

    return JsonResponse({
        'id': record.id,
        'book_title': record.book.title,
        'due_date': record.due_date.isoformat(),
        'borrow_type': record.borrow_type,
        'borrow_days': user.borrow_days,
        'remaining_quota': user.max_borrow_count - BorrowRecord.objects.filter(
            user=user, status__in=['borrowed', 'overdue']
        ).count(),
        'message': f'借阅成功！应还日期：{record.due_date}（{user.borrow_days}天借期）',
    })


# ==================== 还书（事务锁 + 罚金计算） ====================

@login_required(login_url='/login/')
@require_POST
def return_book_api(request):
    """
    还书 — 事务锁 + 罚金自动计算
    逾期每日0.5元（settings.DAILY_FINE_RATE）
    """
    record_id = request.POST.get('record_id')
    if not record_id:
        return JsonResponse({'error': '缺少record_id'}, status=400)

    try:
        record = BorrowRecord.return_book(record_id, request.user)
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'归还失败: {e}'}, status=500)

    return JsonResponse({
        'id': record.id,
        'book_title': record.book.title,
        'return_date': record.return_date.isoformat(),
        'overdue_days': record.overdue_days,
        'fine_amount': float(record.fine_amount),
        'message': f'归还成功！'
                   + (f'逾期{record.overdue_days}天，罚金{record.fine_amount}元' if record.overdue_days > 0 else ''),
    })


# ==================== 续借 ====================

@login_required(login_url='/login/')
@require_POST
def renew_book_api(request):
    """续借 — 延长15天"""
    record_id = request.POST.get('record_id')
    record = get_object_or_404(BorrowRecord, pk=record_id, user=request.user)

    if record.status != 'borrowed':
        return JsonResponse({'error': '只能续借在借状态的图书'}, status=400)
    if record.renewed_date is not None:
        return JsonResponse({'error': '该书已续借过一次，不可再次续借'}, status=400)

    from datetime import timedelta
    record.due_date = record.due_date + timedelta(days=15)
    record.renewed_date = date.today()
    record.borrow_type = 'renewal'
    record.save(update_fields=['due_date', 'renewed_date', 'borrow_type'])

    return JsonResponse({
        'new_due_date': record.due_date.isoformat(),
        'message': '续借成功！',
    })


# ==================== 查询 ====================

@login_required(login_url='/login/')
def my_borrows_api(request):
    """我的借阅记录"""
    status_filter = request.GET.get('status', '')
    qs = BorrowRecord.objects.filter(user=request.user).select_related('book')
    if status_filter:
        qs = qs.filter(status=status_filter)
    qs = qs.order_by('-borrow_date')[:50]

    data = [{
        'id': r.id, 'book_title': r.book.title, 'book_author': r.book.author,
        'borrow_date': r.borrow_date.isoformat(), 'due_date': r.due_date.isoformat(),
        'return_date': r.return_date.isoformat() if r.return_date else None,
        'status': r.status, 'status_display': r.get_status_display(),
        'borrow_type': r.borrow_type, 'fine_amount': float(r.fine_amount),
        'overdue_days': r.overdue_days,
    } for r in qs]

    return JsonResponse({'count': len(data), 'results': data})


@login_required(login_url='/login/')
def overdue_list_api(request):
    """逾期记录"""
    if not request.user.is_staff:
        qs = BorrowRecord.objects.filter(
            user=request.user, status='overdue'
        ).select_related('book')
    else:
        qs = BorrowRecord.objects.filter(
            status='overdue'
        ).select_related('user', 'book').order_by('due_date')[:50]

    data = [{
        'id': r.id, 'username': r.user.username, 'book_title': r.book.title,
        'due_date': r.due_date.isoformat(),
        'overdue_days': r.overdue_days, 'fine_amount': float(r.fine_amount),
    } for r in qs]
    return JsonResponse({'count': len(data), 'results': data})


@login_required(login_url='/login/')
@require_POST
def batch_check_overdue(request):
    """批量标记逾期（管理员操作）"""
    if not request.user.is_staff:
        return JsonResponse({'error': '无权限'}, status=403)
    count = BorrowRecord.batch_check_overdue()
    return JsonResponse({'message': f'已标记 {count} 条逾期记录', 'count': count})


# ==================== 统计 ====================

def borrow_stats_api(request):
    """借阅概览统计"""
    total_active = BorrowRecord.objects.filter(status='borrowed').count()
    overdue_count = BorrowRecord.objects.filter(status='overdue').count()
    elderly_active = BorrowRecord.objects.filter(
        status='borrowed', user__is_elderly=True
    ).count()
    total_fines = BorrowRecord.objects.aggregate(s=Sum('fine_amount'))['s'] or 0

    return JsonResponse({
        'active_borrows': total_active,
        'overdue_count': overdue_count,
        'elderly_active_borrows': elderly_active,
        'total_fines': round(float(total_fines), 2),
    })
