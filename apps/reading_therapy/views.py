"""
阅读疗法模块视图 — 三段式路径完整业务逻辑
阶段1：疗愈书单推荐
阶段2：活动列表/报名/签到
阶段3：评测提交/回访/效果对比报告/个性化推荐
"""
import json
from datetime import date
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q, Avg, Count
from django.conf import settings

from .models import TherapyActivity, UserActivityJoin, TherapyEvaluation
from apps.book.models import Book, TherapyBook


# ==================== 阶段1：疗愈书单 ====================

def therapy_book_list_api(request):
    """疗愈书单列表"""
    dim = request.GET.get('dimension', '')
    qs = TherapyBook.objects.select_related('book').all()
    if dim:
        qs = qs.filter(primary_dimension=dim)
    qs = qs.order_by('-recommend_count', '-feedback_score')[:50]

    return JsonResponse({'count': len(qs), 'results': [{
        'id': tb.id, 'book_id': tb.book_id,
        'title': tb.book.title, 'author': tb.book.author,
        'primary_dimension': tb.primary_dimension,
        'primary_dimension_display': tb.get_primary_dimension_display(),
        'difficulty': tb.difficulty,
        'has_large_print': tb.has_large_print,
        'has_audio': tb.has_audio,
        'therapy_guide': tb.therapy_guide,
        'feedback_score': tb.feedback_score,
    } for tb in qs]})


def therapy_book_detail_api(request, pk):
    tb = get_object_or_404(TherapyBook, pk=pk)
    return JsonResponse({
        'id': tb.id, 'book_id': tb.book_id,
        'title': tb.book.title, 'author': tb.book.author,
        'publisher': tb.book.publisher, 'summary': tb.book.summary,
        'primary_dimension': tb.primary_dimension,
        'primary_dimension_display': tb.get_primary_dimension_display(),
        'secondary_dimensions': json.loads(tb.secondary_dimensions) if tb.secondary_dimensions else [],
        'target_elderly_layers': json.loads(tb.target_elderly_layers) if tb.target_elderly_layers else [],
        'difficulty': tb.difficulty,
        'has_large_print': tb.has_large_print,
        'has_audio': tb.has_audio,
        'therapy_guide': tb.therapy_guide,
        'suggested_duration': tb.suggested_duration,
        'feedback_score': tb.feedback_score,
        'recommend_count': tb.recommend_count,
    })


def therapy_book_recommend_api(request):
    """个性化疗愈书单推荐 — 根据用户分层+历史行为"""
    user = request.user if request.user.is_authenticated else None
    qs = TherapyBook.objects.select_related('book').all()

    if user and user.is_elderly:
        # 匹配老年分层
        layer = user.elderly_layer
        if layer:
            qs = qs.filter(Q(target_elderly_layers__contains=layer) | Q(target_elderly_layers=''))
        # 偏好维度
        if user.prefer_therapy_dimensions:
            try:
                prefs = json.loads(user.prefer_therapy_dimensions)
                qs = qs.filter(primary_dimension__in=prefs) if prefs else qs
            except (json.JSONDecodeError, TypeError):
                pass
        # 老年人优先大字版
        qs = sorted(qs, key=lambda x: (x.has_large_print, x.has_audio, x.feedback_score), reverse=True)
        qs = qs[:20]
    else:
        qs = list(qs.order_by('-feedback_score')[:20])

    return JsonResponse({'count': len(qs), 'results': [{
        'id': tb.id, 'book_id': tb.book_id,
        'title': tb.book.title, 'author': tb.book.author,
        'primary_dimension_display': tb.get_primary_dimension_display(),
        'has_large_print': tb.has_large_print,
        'has_audio': tb.has_audio,
        'therapy_guide': tb.therapy_guide,
        'feedback_score': tb.feedback_score,
    } for tb in qs]})


# ==================== 阶段2：疗愈活动 ====================

def activity_list_api(request):
    """疗愈活动列表"""
    atype = request.GET.get('type', '')
    dim = request.GET.get('dimension', '')

    qs = TherapyActivity.objects.filter(status__in=['published', 'ongoing'])
    if atype:
        qs = qs.filter(activity_type=atype)
    if dim:
        qs = qs.filter(therapy_dimension=dim)
    qs = qs.order_by('-start_time')[:30]

    return JsonResponse({'count': len(qs), 'results': [{
        'id': a.id, 'title': a.title,
        'activity_type': a.activity_type,
        'activity_type_display': a.get_activity_type_display(),
        'location': a.location, 'start_time': a.start_time.isoformat(),
        'max_participants': a.max_participants,
        'current_participants': a.current_participants,
        'available_slots': a.available_slots,
        'is_full': a.is_full,
        'therapy_dimension_display': a.get_therapy_dimension_display(),
        'host_name': a.host.username if a.host else '',
        'description': a.description[:200],
    } for a in qs]})


def activity_detail_api(request, pk):
    a = get_object_or_404(TherapyActivity, pk=pk)
    return JsonResponse({
        'id': a.id, 'title': a.title,
        'activity_type': a.activity_type,
        'activity_type_display': a.get_activity_type_display(),
        'description': a.description,
        'detailed_plan': a.detailed_plan,
        'location': a.location,
        'max_participants': a.max_participants,
        'current_participants': a.current_participants,
        'available_slots': a.available_slots,
        'is_full': a.is_full,
        'start_time': a.start_time.isoformat(),
        'end_time': a.end_time.isoformat(),
        'therapy_dimension_display': a.get_therapy_dimension_display(),
        'host_name': a.host.username if a.host else '',
        'status': a.status,
    })


@login_required(login_url='/login/')
@require_POST
def activity_register_api(request):
    """
    疗愈活动报名
    论文依据：阶段2-活动开展 → 用户参与疗愈活动
    - 校验名额是否已满
    - 一人一活动只能报名一次
    - 自动记录报名前情绪基线
    """
    activity_id = request.POST.get('activity_id')
    activity = get_object_or_404(TherapyActivity, pk=activity_id)

    if activity.is_full:
        return JsonResponse({'error': '活动名额已满'}, status=400)
    if activity.status not in ('published', 'ongoing'):
        return JsonResponse({'error': '该活动当前不可报名'}, status=400)

    # 一人一活动只能报名一次
    if UserActivityJoin.objects.filter(user=request.user, activity=activity).exists():
        return JsonResponse({'error': '您已报名该活动'}, status=400)

    # 记录报名前情绪基线（可选，活动前让参与者填写）
    pre_mood = request.POST.get('pre_mood_score')
    pre_sleep = request.POST.get('pre_sleep_quality')
    pre_anxiety = request.POST.get('pre_anxiety_level')

    join = UserActivityJoin.objects.create(
        user=request.user,
        activity=activity,
        join_status='registered',
        pre_mood_score=float(pre_mood) if pre_mood else None,
        pre_sleep_quality=float(pre_sleep) if pre_sleep else None,
        pre_anxiety_level=float(pre_anxiety) if pre_anxiety else None,
    )

    # 更新活动报名人数
    TherapyActivity.objects.filter(pk=activity.pk).update(
        current_participants=Count('participants', filter=Q(
            participants__join_status__in=['registered', 'attended']
        ))
    )

    return JsonResponse({
        'id': join.id,
        'message': '报名成功！请按时参加活动',
    })


@login_required(login_url='/login/')
@require_POST
def activity_signin_api(request, pk):
    """活动签到 — 馆员或用户本人签到"""
    join = get_object_or_404(UserActivityJoin,
                              activity_id=pk, user=request.user)
    if join.join_status != 'registered':
        return JsonResponse({'error': '当前状态不可签到'}, status=400)

    join.join_status = 'attended'
    join.attended_at = date.today()
    join.save(update_fields=['join_status', 'attended_at'])

    # 更新用户社会参与指数（获得感-社会参与维度）
    user = request.user
    user.participation_score += 0.5
    user.save(update_fields=['participation_score'])

    return JsonResponse({'message': '签到成功！', 'participation_score': user.participation_score})


@login_required(login_url='/login/')
def my_activities_api(request):
    """我的活动参与记录"""
    joins = UserActivityJoin.objects.filter(
        user=request.user
    ).select_related('activity').order_by('-registered_at')[:30]

    return JsonResponse({'count': len(joins), 'results': [{
        'id': j.id, 'activity_title': j.activity.title,
        'activity_type_display': j.activity.get_activity_type_display(),
        'start_time': j.activity.start_time.isoformat(),
        'join_status': j.join_status,
        'pre_mood_score': j.pre_mood_score,
        'post_mood_score': j.post_mood_score,
        'has_evaluation': j.evaluations.exists(),
    } for j in joins]})


# ==================== 阶段3：疗愈评测 ====================

@login_required(login_url='/login/')
@require_POST
def evaluation_submit_api(request):
    """
    疗愈效果评测提交
    论文依据：阶段3-效果反馈闭环
    - 支持多次回访评测（活动后即时/1周/1月/3月）
    - 自动计算综合改善指数
    """
    join_id = request.POST.get('activity_join_id')
    eval_timing = request.POST.get('eval_timing', 'post_test')
    anxiety = request.POST.get('anxiety_score')
    sleep_q = request.POST.get('sleep_quality_score')
    loneliness = request.POST.get('loneliness_score')
    life_sat = request.POST.get('life_satisfaction_score')
    social = request.POST.get('social_engagement_score')
    feedback = request.POST.get('open_feedback', '')

    join = None
    if join_id:
        try:
            join = UserActivityJoin.objects.get(pk=join_id, user=request.user)
        except UserActivityJoin.DoesNotExist:
            pass

    # 找活动前评测做对比
    pre_eval = None
    if join:
        pre_eval = TherapyEvaluation.objects.filter(
            activity_join=join, eval_timing='pre_test'
        ).first()

    evaluation = TherapyEvaluation.objects.create(
        user=request.user,
        activity_join=join,
        eval_timing=eval_timing,
        anxiety_score=float(anxiety) if anxiety else None,
        sleep_quality_score=float(sleep_q) if sleep_q else None,
        loneliness_score=float(loneliness) if loneliness else None,
        life_satisfaction_score=float(life_sat) if life_sat else None,
        social_engagement_score=float(social) if social else None,
        open_feedback=feedback,
    )

    # 自动计算改善指数
    evaluation.overall_improvement = evaluation.compute_improvement(pre_eval)
    evaluation.save(update_fields=['overall_improvement'])

    # 同步更新参与记录的活动后情绪
    if join and eval_timing == 'post_test':
        if anxiety is not None:
            join.post_mood_score = float(anxiety)
            join.save(update_fields=['post_mood_score'])

    # 更新用户情感慰藉指数（获得感-情感慰藉维度）
    if evaluation.overall_improvement > 0:
        user = request.user
        user.comfort_score += min(evaluation.overall_improvement / 100, 2.0)
        user.save(update_fields=['comfort_score'])

    return JsonResponse({
        'id': evaluation.id,
        'overall_improvement': evaluation.overall_improvement,
        'message': '评测提交成功！感谢您的反馈',
    })


@login_required(login_url='/login/')
def evaluation_history_api(request):
    """我的评测历史"""
    evals = TherapyEvaluation.objects.filter(
        user=request.user
    ).order_by('-created_at')[:30]

    return JsonResponse({'count': len(evals), 'results': [{
        'id': e.id, 'eval_timing': e.eval_timing,
        'eval_timing_display': e.get_eval_timing_display(),
        'anxiety_score': e.anxiety_score,
        'sleep_quality_score': e.sleep_quality_score,
        'loneliness_score': e.loneliness_score,
        'life_satisfaction_score': e.life_satisfaction_score,
        'overall_improvement': e.overall_improvement,
        'created_at': e.created_at.isoformat(),
    } for e in evals]})


def evaluation_report_api(request, user_id):
    """疗愈效果个人报告 — 疗愈前后对比"""
    user = get_object_or_404(User, pk=user_id)
    evals = TherapyEvaluation.objects.filter(user=user).order_by('-created_at')[:20]

    # 计算平均改善
    avg_improvement = evals.filter(overall_improvement__gt=0).aggregate(
        a=Avg('overall_improvement'))['a'] or 0

    return JsonResponse({
        'username': user.username,
        'age': user.age,
        'elderly_layer': user.get_elderly_layer_display() if user.elderly_layer else '',
        'total_evaluations': evals.count(),
        'avg_improvement': round(avg_improvement, 2),
        'history': [{
            'eval_timing': e.eval_timing,
            'anxiety_score': e.anxiety_score,
            'sleep_quality_score': e.sleep_quality_score,
            'overall_improvement': e.overall_improvement,
            'date': e.created_at.strftime('%Y-%m-%d'),
        } for e in evals],
    })


def before_after_chart_api(request, user_id):
    """疗愈前后对比图表数据"""
    user = get_object_or_404(User, pk=user_id)
    pre = TherapyEvaluation.objects.filter(
        user=user, eval_timing='pre_test').order_by('-created_at').first()
    post = TherapyEvaluation.objects.filter(
        user=user, eval_timing='post_test').order_by('-created_at').first()

    dimensions = [
        {'name': '焦虑水平', 'pre': pre.anxiety_score if pre else 0, 'post': post.anxiety_score if post else 0},
        {'name': '睡眠质量', 'pre': pre.sleep_quality_score if pre else 0, 'post': post.sleep_quality_score if post else 0},
        {'name': '孤独感', 'pre': pre.loneliness_score if pre else 0, 'post': post.loneliness_score if post else 0},
        {'name': '生活满意度', 'pre': pre.life_satisfaction_score if pre else 0, 'post': post.life_satisfaction_score if post else 0},
    ]

    return JsonResponse({
        'username': user.username,
        'dimensions': dimensions,
        'overall_improvement': post.overall_improvement if post else 0,
    })


# ==================== 个性化推荐 ====================

@login_required(login_url='/login/')
def personalized_recommend_api(request):
    """
    个性化分众推荐
    论文依据：普通用户/老年用户分层推送
    - 老人优先：大字疗愈图书 + 慢病心理康养资讯
    - 普通用户：热门图书 + 通用健康资讯
    """
    user = request.user
    is_elderly = user.is_elderly

    # 图书推荐
    if is_elderly:
        # 老年：疗愈书单优先 + 健康养生类 + 大字版
        books = Book.objects.filter(
            is_active=True, available_copies__gt=0,
            is_therapy_book=True
        ).order_by('-therapy_score')[:6]

        # 补充热门健康类
        if books.count() < 6:
            extra = Book.objects.filter(
                is_active=True, available_copies__gt=0,
                category__in=['health', 'medical', 'psych']
            ).exclude(pk__in=[b.pk for b in books])[:6 - books.count()]
            books = list(books) + list(extra)
    else:
        books = Book.objects.filter(
            is_active=True, available_copies__gt=0
        ).order_by('-created_at')[:6]

    # 资讯推荐
    from apps.health.models import HealthArticle
    if is_elderly:
        articles = HealthArticle.objects.filter(
            is_published=True, is_marketing=False,
            target_audience='elderly'
        ).order_by('-therapy_score', '-published_at')[:6]
    else:
        articles = HealthArticle.objects.filter(
            is_published=True, is_marketing=False
        ).order_by('-published_at')[:6]

    return JsonResponse({
        'user_is_elderly': is_elderly,
        'elderly_layer': user.get_elderly_layer_display() if user.elderly_layer else '',
        'books': [{'id': b.id, 'title': b.title, 'author': b.author,
                    'therapy_score': b.therapy_score,
                    'is_therapy_book': b.is_therapy_book,
                    'category': b.get_category_display(),
                    } for b in books],
        'articles': [{'id': a.id, 'title': a.title,
                       'therapy_tags': json.loads(a.therapy_tags) if a.therapy_tags else [],
                       } for a in articles],
    })


# ==================== 前端页面 ====================

@login_required(login_url='/login/')
def therapy_page(request):
    """阅读疗法专区页面"""
    return render(request, 'therapy.html')
