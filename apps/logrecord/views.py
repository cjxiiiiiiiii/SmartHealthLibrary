"""
统计分析模块 — ECharts图表接口 + CSV/Excel数据导出
论文依据：解决短板3 + 实证研究数据支撑
"""
import csv, json
from datetime import date, timedelta
from io import StringIO
from django.http import JsonResponse, HttpResponse
from django.db.models import Count, Q, Avg, Sum
from django.db.models.functions import TruncDate, ExtractHour
from django.conf import settings
from .models import BrowseLog
from apps.borrow.models import BorrowRecord
from apps.book.models import Book
from apps.health.models import HealthArticle
from apps.reading_therapy.models import TherapyActivity, UserActivityJoin, TherapyEvaluation
from apps.user.models import User


def dashboard_charts(request):
    """仪表盘概览"""
    today = date.today()
    return JsonResponse({
        'elderly_users': User.objects.filter(is_elderly=True).count(),
        'total_users': User.objects.count(),
        'active_therapy_activities': TherapyActivity.objects.filter(status__in=['published','ongoing']).count(),
        'therapy_participants': UserActivityJoin.objects.filter(join_status='attended').count(),
        'total_evaluations': TherapyEvaluation.objects.count(),
        'total_books': Book.objects.filter(is_active=True).count(),
        'available_books': Book.objects.filter(is_active=True, available_copies__gt=0).count(),
        'total_articles': HealthArticle.objects.filter(is_published=True).count(),
        'today_borrow': BorrowRecord.objects.filter(borrow_date=today).count(),
        'today_visits': BrowseLog.objects.filter(date=today).count(),
        'active_borrows': BorrowRecord.objects.filter(status='borrowed').count(),
        'overdue_borrows': BorrowRecord.objects.filter(status='overdue').count(),
    })


def borrow_trend_charts(request):
    days = int(request.GET.get('days', 30))
    end = date.today()
    start = end - timedelta(days=days)
    b = BorrowRecord.objects.filter(borrow_date__gte=start).annotate(d=TruncDate('borrow_date')).values('d').annotate(c=Count('id')).order_by('d')
    r = BorrowRecord.objects.filter(return_date__gte=start).annotate(d=TruncDate('return_date')).values('d').annotate(c=Count('id')).order_by('d')
    e = BorrowRecord.objects.filter(borrow_date__gte=start, user__is_elderly=True).annotate(d=TruncDate('borrow_date')).values('d').annotate(c=Count('id')).order_by('d')
    dates = [(start + timedelta(days=i)).isoformat() for i in range(days + 1)]
    bm = {x['d'].isoformat(): x['c'] for x in b}; rm = {x['d'].isoformat(): x['c'] for x in r}; em = {x['d'].isoformat(): x['c'] for x in e}
    return JsonResponse({'dates': dates, 'series': [
        {'name': '借阅量', 'data': [bm.get(d, 0) for d in dates]},
        {'name': '归还量', 'data': [rm.get(d, 0) for d in dates]},
        {'name': '老年借阅', 'data': [em.get(d, 0) for d in dates]}]})


def age_distribution_charts(request):
    layers = User.objects.filter(is_elderly=True).values('elderly_layer').annotate(c=Count('id')).order_by('elderly_layer')
    return JsonResponse([{'name': dict(settings.ELDERLY_LAYER_CHOICES).get(l['elderly_layer'],l['elderly_layer']), 'value': l['c']} for l in layers], safe=False)


def therapy_participation_charts(request):
    stats = TherapyActivity.objects.filter(status__in=['published','ongoing','finished']).annotate(c=Count('participants',filter=Q(participants__join_status='attended'))).values('title','c','activity_type').order_by('-c')[:10]
    return JsonResponse([{'name':s['title'][:20],'type':s['activity_type'],'value':s['c']} for s in stats], safe=False)


def therapy_mood_compare_charts(request):
    pre_avg = UserActivityJoin.objects.filter(pre_mood_score__isnull=False).aggregate(a=Avg('pre_mood_score'))['a'] or 0
    post_avg = UserActivityJoin.objects.filter(post_mood_score__isnull=False).aggregate(a=Avg('post_mood_score'))['a'] or 0
    evals = TherapyEvaluation.objects.filter(anxiety_score__isnull=False).select_related('user').order_by('-created_at')[:20]
    return JsonResponse({
        'pre_mood_avg': round(pre_avg,2), 'post_mood_avg': round(post_avg,2),
        'improvement': round(post_avg - pre_avg, 2),
        'recent_evaluations': [{'username':e.user.username,'anxiety':e.anxiety_score,'sleep':e.sleep_quality_score,'satisfaction':e.life_satisfaction_score,'loneliness':e.loneliness_score,'timing':e.eval_timing,'date':e.created_at.strftime('%m-%d')} for e in evals]})


def hourly_distribution_charts(request):
    all_h = BrowseLog.objects.annotate(h=ExtractHour('timestamp')).values('h').annotate(c=Count('id')).order_by('h')
    t_h = BrowseLog.objects.filter(is_therapy_related=True).annotate(h=ExtractHour('timestamp')).values('h').annotate(c=Count('id')).order_by('h')
    am = {x['h']:x['c'] for x in all_h}; tm = {x['h']:x['c'] for x in t_h}
    return JsonResponse({'hours':list(range(24)),'series':[{'name':'全部浏览','data':[am.get(h,0) for h in range(24)]},{'name':'疗愈行为','data':[tm.get(h,0) for h in range(24)]}]})


def urban_rural_charts(request):
    rural = User.objects.filter(is_elderly=True).filter(Q(address__contains='村')|Q(address__contains='镇')|Q(address__contains='乡')|Q(elderly_special_tags__contains='rural')).count()
    urban = User.objects.filter(is_elderly=True).count() - rural
    return JsonResponse([{'name':'城镇','value':urban},{'name':'农村','value':max(rural,0)}], safe=False)


def user_activity_charts(request):
    """用户活跃度排行"""
    stats = BrowseLog.objects.filter(user__isnull=False).values('user__username').annotate(
        total=Count('id'), articles=Count('id',filter=Q(content_type='article')),
        books=Count('id',filter=Q(content_type='book')), borrows=Count('id',filter=Q(action='borrow'))
    ).order_by('-total')[:15]
    return JsonResponse(list(stats), safe=False)


def article_category_charts(request):
    """健康资讯分类统计"""
    from apps.health.models import HealthCategory
    stats = HealthCategory.objects.annotate(c=Count('articles',filter=Q(articles__is_published=True))).values('name','c').order_by('-c')
    return JsonResponse([{'name':s['name'],'value':s['c']} for s in stats], safe=False)


def user_activity_summary(request):
    """用户行为摘要统计"""
    total_logs = BrowseLog.objects.count()
    today_logs = BrowseLog.objects.filter(date=date.today()).count()
    avg_daily = BrowseLog.objects.values('date').annotate(c=Count('id')).aggregate(a=Avg('c'))['a'] or 0
    return JsonResponse({
        'total_logs': total_logs, 'today_logs': today_logs,
        'avg_daily': round(avg_daily, 1),
        'article_reads': BrowseLog.objects.filter(content_type='article').count(),
        'book_views': BrowseLog.objects.filter(content_type='book').count(),
        'therapy_logs': BrowseLog.objects.filter(is_therapy_related=True).count(),
    })


# ==================== 导出 ====================

def export_behavior_csv(request):
    resp = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    resp['Content-Disposition'] = f'attachment; filename="behavior_logs_{date.today()}.csv"'
    resp.write('﻿')
    w = csv.writer(resp)
    w.writerow(['id','timestamp','username','is_elderly','elderly_layer','action','content_type','content_id','is_therapy_related','device','duration_ms','path'])
    for log in BrowseLog.objects.select_related('user').order_by('-timestamp')[:10000]:
        w.writerow([log.id, log.timestamp.isoformat(), log.user.username if log.user else '', 1 if log.is_elderly_user else 0, log.elderly_layer_snapshot, log.action, log.content_type, log.content_id or '', 1 if log.is_therapy_related else 0, log.device_type, log.duration_ms or '', log.path])
    return resp


def export_therapy_dataset(request):
    resp = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    resp['Content-Disposition'] = f'attachment; filename="therapy_dataset_{date.today()}.csv"'
    resp.write('﻿')
    w = csv.writer(resp)
    w.writerow(['user_id','username','age','elderly_layer','gender','activity_title','activity_type','pre_mood','post_mood','mood_change','anxiety_score','sleep_quality','loneliness_score','life_satisfaction','social_engagement','eval_timing','overall_improvement','created_at'])
    for e in TherapyEvaluation.objects.select_related('user','activity_join__activity').order_by('-created_at'):
        pre = e.activity_join.pre_mood_score if e.activity_join else None
        post = e.activity_join.post_mood_score if e.activity_join else None
        ch = (post - pre) if pre and post else None
        w.writerow([e.user_id, e.user.username, e.user.age, e.user.get_elderly_layer_display() if e.user.elderly_layer else '', e.user.gender, e.activity_join.activity.title if e.activity_join else '', e.activity_join.activity.activity_type if e.activity_join else '', pre, post, ch, e.anxiety_score, e.sleep_quality_score, e.loneliness_score, e.life_satisfaction_score, e.social_engagement_score, e.eval_timing, e.overall_improvement, e.created_at.isoformat()])
    return resp


def export_elderly_basic_xls(request):
    import xlwt
    from io import BytesIO
    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('老年用户数据')
    for i,h in enumerate(['ID','用户名','年龄','分层','性别','手机','注册时间','借阅次数','活动参与','疗愈评测','获得感总分']):
        ws.write(0,i,h)
    for row,u in enumerate(User.objects.filter(is_elderly=True), 1):
        ws.write(row,0,u.id); ws.write(row,1,u.username); ws.write(row,2,u.age or '')
        ws.write(row,3,u.get_elderly_layer_display()); ws.write(row,4,u.get_gender_display())
        ws.write(row,5,u.phone); ws.write(row,6,u.created_at.strftime('%Y-%m-%d'))
        ws.write(row,7,u.borrow_records.count()); ws.write(row,8,u.activity_joins.count())
        ws.write(row,9,u.therapy_evaluations.count())
        ws.write(row,10,round(u.identity_score+u.access_score+u.participation_score+u.comfort_score,2))
    buf = BytesIO(); wb.save(buf); buf.seek(0)
    return HttpResponse(buf.getvalue(), content_type='application/vnd.ms-excel')
