"""
健康资讯模块视图 — 文章CRUD / 老年Feed / 疗愈标签过滤 / 爬虫 / jieba重分析
"""
import json, threading
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.conf import settings
from django.db.models import Q, F

from .models import HealthCategory, HealthArticle
from apps.core.therapy import tagger


# ==================== 文章API ====================

def article_list_api(request):
    """文章列表 — 支持分类/疗愈维度过滤"""
    page = int(request.GET.get('page', 1))
    category = request.GET.get('category', '')
    audience = request.GET.get('audience', '')
    therapy_dim = request.GET.get('therapy_dim', '')
    exclude_marketing = request.GET.get('exclude_marketing', '1') == '1'

    qs = HealthArticle.objects.filter(is_published=True).select_related('category')
    if category:
        qs = qs.filter(category_id=category)
    if audience:
        qs = qs.filter(target_audience=audience)
    if therapy_dim:
        qs = qs.filter(therapy_tags__contains=therapy_dim)
    if exclude_marketing:
        qs = qs.filter(is_marketing=False)

    qs = qs.order_by('-published_at')
    pager = Paginator(qs, settings.PAGE_SIZE)
    page_obj = pager.get_page(page)

    data = [{
        'id': a.id, 'title': a.title, 'summary': a.summary,
        'category_name': a.category.name if a.category else '',
        'source': a.source, 'target_audience': a.target_audience,
        'target_display': a.get_target_audience_display(),
        'view_count': a.view_count, 'like_count': a.like_count,
        'therapy_tags': json.loads(a.therapy_tags) if a.therapy_tags else [],
        'therapy_score': a.therapy_score,
        'is_marketing': a.is_marketing,
        'large_font_friendly': a.large_font_friendly,
        'cover_image': a.cover_image.url if a.cover_image else '',
        'published_at': a.published_at.isoformat() if a.published_at else '',
    } for a in page_obj]

    return JsonResponse({'count': pager.count, 'page': page, 'results': data})


def article_detail_api(request, pk):
    a = get_object_or_404(HealthArticle, pk=pk, is_published=True)
    return JsonResponse({
        'id': a.id, 'title': a.title, 'content': a.content, 'summary': a.summary,
        'category_name': a.category.name if a.category else '',
        'source': a.source, 'source_url': a.source_url,
        'target_audience': a.target_audience,
        'view_count': a.view_count, 'like_count': a.like_count,
        'therapy_tags': json.loads(a.therapy_tags) if a.therapy_tags else [],
        'therapy_score': a.therapy_score,
        'large_font_friendly': a.large_font_friendly,
        'published_at': a.published_at.isoformat() if a.published_at else '',
    })


def category_list_api(request):
    cats = HealthCategory.objects.annotate(
        article_count=Count('articles', filter=Q(articles__is_published=True))
    ).order_by('sort_order')
    return JsonResponse([{
        'id': c.id, 'name': c.name, 'description': c.description,
        'icon': c.icon, 'is_elderly_featured': c.is_elderly_featured,
        'article_count': c.article_count,
    } for c in cats], safe=False)


# ==================== 老年Feed（分众推荐） ====================

def elderly_feed_api(request):
    """
    老年用户专属资讯Feed
    论文依据：分众推荐 → 老人优先慢病心理康养资讯
    自动过滤营销内容
    """
    page = int(request.GET.get('page', 1))
    dim = request.GET.get('therapy_dim', '')

    # 老年Feed：仅显示 target_audience='elderly' 的文章
    qs = HealthArticle.objects.filter(
        is_published=True, is_marketing=False,
        target_audience='elderly'
    ).order_by('-therapy_score', '-published_at')

    if dim:
        qs = qs.filter(therapy_tags__contains=dim)

    pager = Paginator(qs, settings.PAGE_SIZE)
    page_obj = pager.get_page(page)

    data = [{
        'id': a.id, 'title': a.title, 'summary': a.summary,
        'therapy_tags': json.loads(a.therapy_tags) if a.therapy_tags else [],
        'therapy_score': a.therapy_score,
        'view_count': a.view_count,
        'cover_image': a.cover_image.url if a.cover_image else '',
        'published_at': a.published_at.isoformat() if a.published_at else '',
    } for a in page_obj]

    return JsonResponse({'count': pager.count, 'results': data})


def therapy_tagged_articles(request):
    """按疗愈维度筛选文章"""
    dim = request.GET.get('dimension', '')
    qs = HealthArticle.objects.filter(
        is_published=True, therapy_tags__contains=dim
    ).order_by('-therapy_score')[:30]

    data = [{
        'id': a.id, 'title': a.title, 'therapy_tags': json.loads(a.therapy_tags) if a.therapy_tags else [],
        'therapy_score': a.therapy_score,
    } for a in qs]
    return JsonResponse({'count': len(data), 'results': data})


@require_POST
def article_increment_view(request, pk):
    """文章阅读量+1"""
    HealthArticle.objects.filter(pk=pk).update(view_count=F('view_count') + 1)
    return JsonResponse({'ok': True})


# ==================== 爬虫触发 ====================

@user_passes_test(lambda u: u.is_staff)
@require_POST
def trigger_health_crawler(request):
    """触发健康资讯爬虫"""
    source = request.POST.get('source', 'all')
    max_articles = int(request.POST.get('max', 20))
    result = {}

    def _run():
        try:
            from apps.health.crawler import run_crawler
            result['data'] = run_crawler(source=source, max_articles=max_articles)
        except Exception as e:
            result['error'] = str(e)

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    t.join(timeout=120)

    if result.get('error'):
        return JsonResponse({'error': result['error']}, status=500)
    return JsonResponse({'message': '爬取完成', **(result.get('data') or {})})


@user_passes_test(lambda u: u.is_staff)
@require_POST
def trigger_therapy_crawler(request):
    """触发阅读疗法文献爬虫"""
    max_articles = int(request.POST.get('max', 10))
    result = {}

    def _run():
        try:
            from apps.health.reading_therapy_crawler import run_therapy_crawler
            result['data'] = run_therapy_crawler(max_articles=max_articles, admin_user=request.user)
        except Exception as e:
            result['error'] = str(e)

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    t.join(timeout=120)

    if result.get('error'):
        return JsonResponse({'error': result['error']}, status=500)
    return JsonResponse({'message': '疗愈文献抓取完成', **(result.get('data') or {})})


# ==================== jieba重分析 ====================

@user_passes_test(lambda u: u.is_staff)
@require_POST
def reanalyze_therapy_tags(request):
    """批量重新分析所有文章的jieba疗愈标签"""
    updated = 0
    for a in HealthArticle.objects.all():
        result = tagger.classify_article(a.title, a.content)
        a.therapy_tags = json.dumps(result['therapy_tags'], ensure_ascii=False)
        a.therapy_score = sum(result['therapy_scores'].values())
        a.is_marketing = result['is_marketing']
        a.save(update_fields=['therapy_tags', 'therapy_score', 'is_marketing'])
        if result['therapy_tags']:
            updated += 1

    return JsonResponse({
        'message': f'已重新分析 {updated}/{HealthArticle.objects.count()} 篇文章',
        'updated': updated,
    })
