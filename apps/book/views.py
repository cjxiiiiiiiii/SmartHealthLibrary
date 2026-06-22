"""
图书模块视图 — CRUD / 疗愈书单 / 老年推荐 / 爬虫触发 / Excel导出
"""
import json, random
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.db.models import Count, Q, F
from django.core.paginator import Paginator
from django.utils import timezone

from .models import Book, TherapyBook
from apps.core.therapy import tagger


# ==================== 图书API ====================

def book_list_api(request):
    """图书列表 — 支持分类/老年分层过滤"""
    page = int(request.GET.get('page', 1))
    category = request.GET.get('category', '')
    search = request.GET.get('search', '')
    is_therapy = request.GET.get('therapy', '')
    is_elderly_friendly = request.GET.get('elderly', '')

    qs = Book.objects.filter(is_active=True).select_related()
    if category:
        qs = qs.filter(category=category)
    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(author__icontains=search))
    if is_therapy == '1':
        qs = qs.filter(is_therapy_book=True)
    if is_elderly_friendly == '1':
        # 老年用户优先：大字版 + 疗愈标签
        qs = qs.filter(
            Q(therapy_score__gt=0) | Q(summary__icontains='大字')
        ).order_by('-therapy_score')

    qs = qs.order_by('-created_at')
    pager = Paginator(qs, settings.PAGE_SIZE)
    page_obj = pager.get_page(page)

    data = [{
        'id': b.id, 'title': b.title, 'author': b.author,
        'category': b.category, 'category_display': b.get_category_display(),
        'publisher': b.publisher, 'publish_year': b.publish_year,
        'total_copies': b.total_copies, 'available_copies': b.available_copies,
        'summary': b.summary, 'location': b.location,
        'therapy_tags': json.loads(b.therapy_tags) if b.therapy_tags else [],
        'therapy_score': b.therapy_score,
        'is_therapy_book': b.is_therapy_book,
        'is_available': b.is_available,
    } for b in page_obj]

    return JsonResponse({
        'count': pager.count, 'page': page,
        'total_pages': pager.num_pages, 'results': data,
    })


def book_detail_api(request, pk):
    b = get_object_or_404(Book, pk=pk)
    return JsonResponse({
        'id': b.id, 'title': b.title, 'author': b.author,
        'category': b.category, 'publisher': b.publisher,
        'publish_year': b.publish_year, 'summary': b.summary,
        'total_copies': b.total_copies, 'available_copies': b.available_copies,
        'is_available': b.is_available, 'location': b.location,
        'therapy_tags': json.loads(b.therapy_tags) if b.therapy_tags else [],
        'therapy_score': b.therapy_score,
        'is_therapy_book': b.is_therapy_book,
    })


def books_by_category(request):
    """各分类图书数量 — 前端ECharts用"""
    stats = Book.objects.filter(is_active=True).values('category').annotate(
        total=Count('id'), available=Count('id', filter=Q(available_copies__gt=0))
    ).order_by('-total')
    return JsonResponse([{
        'category': s['category'],
        'category_name': dict(Book.CATEGORY_CHOICES).get(s['category'], s['category']),
        'total': s['total'], 'available': s['available'],
    } for s in stats])


# ==================== 疗愈书单 ====================

def therapy_book_list(request):
    """疗愈书单列表 — 按疗愈维度分类"""
    dim = request.GET.get('dimension', '')
    layer = request.GET.get('layer', '')

    qs = TherapyBook.objects.select_related('book').all()
    if dim:
        qs = qs.filter(primary_dimension=dim)
    if layer:
        qs = qs.filter(target_elderly_layers__contains=layer)

    qs = qs.order_by('-recommend_count', '-feedback_score')
    data = [{
        'id': tb.id, 'book_id': tb.book_id,
        'title': tb.book.title, 'author': tb.book.author,
        'primary_dimension': tb.primary_dimension,
        'primary_dimension_display': tb.get_primary_dimension_display(),
        'difficulty': tb.difficulty,
        'has_large_print': tb.has_large_print,
        'has_audio': tb.has_audio,
        'therapy_guide': tb.therapy_guide,
        'feedback_score': tb.feedback_score,
        'recommend_count': tb.recommend_count,
    } for tb in qs[:30]]

    return JsonResponse({'count': len(data), 'results': data})


def therapy_book_recommend(request):
    """
    个性化疗愈书单推荐
    根据用户分层标签 + 历史行为推荐匹配疗愈维度
    """
    user = request.user if request.user.is_authenticated else None
    dim = request.GET.get('dimension', '')

    if user and user.is_elderly:
        # 根据用户偏好维度推荐
        if user.prefer_therapy_dimensions:
            try:
                prefs = json.loads(user.prefer_therapy_dimensions)
                dim = prefs[0] if prefs else ''
            except (json.JSONDecodeError, IndexError):
                pass

        # 根据老年分层推荐
        layer = user.elderly_layer
        if layer:
            qs = TherapyBook.objects.filter(
                Q(target_elderly_layers__contains=layer) |
                Q(difficulty='easy', has_large_print=True)
            ).order_by('-feedback_score')[:20]
        else:
            qs = TherapyBook.objects.order_by('-feedback_score')[:20]
    else:
        qs = TherapyBook.objects.order_by('-feedback_score')[:20]

    if dim:
        qs = qs.filter(primary_dimension=dim)

    data = [{
        'id': tb.id, 'book_id': tb.book_id,
        'title': tb.book.title, 'author': tb.book.author,
        'primary_dimension': tb.primary_dimension,
        'primary_dimension_display': tb.get_primary_dimension_display(),
        'has_large_print': tb.has_large_print,
        'has_audio': tb.has_audio,
        'therapy_guide': tb.therapy_guide,
        'feedback_score': tb.feedback_score,
    } for tb in qs[:20]]

    return JsonResponse({'count': len(data), 'results': data})


# ==================== 老年推荐 ====================

def elderly_recommend_books(request):
    """
    老年用户分层推荐
    论文依据：刘一鸣获得感-资源可及维度 → 分众推荐
    老人优先：大字版疗愈图书、慢病康养类
    """
    # 优先疗愈标签书 + 大字版 + 健康/医学/心理类
    qs = Book.objects.filter(
        is_active=True, available_copies__gt=0
    ).filter(
        Q(is_therapy_book=True) |
        Q(therapy_score__gt=0) |
        Q(category__in=['health', 'medical', 'psych', 'diet'])
    ).order_by('-therapy_score', '-created_at')[:30]

    data = [{
        'id': b.id, 'title': b.title, 'author': b.author,
        'category_display': b.get_category_display(),
        'therapy_score': b.therapy_score,
        'is_therapy_book': b.is_therapy_book,
        'available_copies': b.available_copies,
        'total_copies': b.total_copies,
        'is_available': b.is_available,
        'publisher': b.publisher,
    } for b in qs]

    return JsonResponse({'count': len(data), 'results': data})


# ==================== 爬虫触发 ====================

@user_passes_test(lambda u: u.is_staff)
@require_POST
def trigger_book_crawler(request):
    """管理员触发图书爬虫（从当当网抓取）"""
    import threading
    source = request.POST.get('source', 'dangdang')
    max_books = int(request.POST.get('max', 20))

    result = {}

    def _run():
        try:
            from apps.book.crawler import run_book_crawler
            result['data'] = run_book_crawler(source=source, max_books=max_books)
        except Exception as e:
            result['error'] = str(e)

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    t.join(timeout=120)

    if result.get('error'):
        return JsonResponse({'error': result['error']}, status=500)
    return JsonResponse({
        'message': f'爬取完成', **(result.get('data') or {}),
    })


# ==================== Excel导出 ====================

@user_passes_test(lambda u: u.is_staff)
def export_elderly_books_excel(request):
    """导出老年用户借阅数据Excel"""
    import xlwt
    from io import BytesIO

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('老年借阅数据')

    # 表头
    headers = ['用户名', '年龄', '分层', '书名', '作者', '借阅日期', '应还日期', '状态', '罚金']
    for col, h in enumerate(headers):
        ws.write(0, col, h)

    # 数据
    from apps.borrow.models import BorrowRecord
    records = BorrowRecord.objects.filter(
        user__is_elderly=True
    ).select_related('user', 'book').order_by('-borrow_date')[:500]

    for row, rec in enumerate(records, 1):
        ws.write(row, 0, rec.user.username)
        ws.write(row, 1, rec.user.age or '')
        ws.write(row, 2, rec.user.get_elderly_layer_display() if rec.user.elderly_layer else '')
        ws.write(row, 3, rec.book.title)
        ws.write(row, 4, rec.book.author)
        ws.write(row, 5, rec.borrow_date.isoformat())
        ws.write(row, 6, rec.due_date.isoformat())
        ws.write(row, 7, rec.get_status_display())
        ws.write(row, 8, float(rec.fine_amount))

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    resp = HttpResponse(output.getvalue(),
                        content_type='application/vnd.ms-excel')
    resp['Content-Disposition'] = 'attachment; filename="elderly_borrow_data.xls"'
    return resp
