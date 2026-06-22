"""
用户模块视图 — 登录/注册/老年模式切换/分层统计
"""
import json
from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.db.models import Count, Q

from .models import User


# ==================== 前端页面 ====================

def login_view(request):
    """登录页 — 支持常规/老年双模板"""
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        import logging
        logger = logging.getLogger('behavior')
        logger.info(f'[LOGIN] Attempt: {username}')

        # 手动认证（绕过可能的中间件问题）
        from django.contrib.auth import get_user_model
        UserModel = get_user_model()
        user = None
        try:
            u = UserModel._default_manager.get_by_natural_key(username)
            if u.check_password(password):
                user = u
        except UserModel.DoesNotExist:
            pass

        if user:
            login(request, user)
            logger.info(f'[LOGIN] Success: {username}')
            next_url = request.GET.get('next', '/home/')
            return redirect(next_url)

        logger.warning(f'[LOGIN] Failed: {username}')
        return render(request, 'login.html', {'error': '用户名或密码错误'})
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('/login/')


@login_required(login_url='/login/')
def home_view(request):
    """首页 — 根据老年分层差异化推荐"""
    return render(request, 'home.html')


@login_required(login_url='/login/')
def profile_view(request):
    return render(request, 'profile.html')


@login_required(login_url='/login/')
def books_page_view(request):
    return render(request, 'books.html')


@login_required(login_url='/login/')
def health_page_view(request):
    return render(request, 'health.html')


@login_required(login_url='/login/')
def stats_page_view(request):
    return render(request, 'stats.html')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': '用户名已存在'})
        user = User.objects.create_user(
            username=username, password=password,
            role='reader',
            birthday=request.POST.get('birthday') or None,
            gender=request.POST.get('gender', 'U'),
            phone=request.POST.get('phone', ''),
        )
        login(request, user)
        return redirect('/home/')
    return render(request, 'register.html')


# ==================== 老年模式Cookie切换 ====================

@require_POST
def elderly_mode_toggle(request):
    """
    老年模式一键切换 — Cookie控制
    论文依据：老年适老化双模板机制
    - Cookie设为1 → 页面对比度增强、字号放大、简化操作
    - Cookie设为0 → 常规模板
    """
    enable = request.POST.get('enable', '1') == '1'
    response = JsonResponse({
        'elderly_mode': enable,
        'message': '老年模式已开启' if enable else '已切换为常规模式',
        'font_size': '1.5rem' if enable else '1rem',
    })
    response.set_cookie(
        settings.ELDERLY_MODE_COOKIE_NAME,
        '1' if enable else '0',
        max_age=settings.ELDERLY_MODE_COOKIE_AGE,
        httponly=False, samesite='Lax',
    )
    return response


# ==================== 管理员：老年分层统计 ====================

@user_passes_test(lambda u: u.is_staff)
def elderly_list_api(request):
    """老年用户列表 — 按分层筛选"""
    layer = request.GET.get('layer', '')
    tag = request.GET.get('tag', '')

    qs = User.objects.filter(is_elderly=True)
    if layer:
        qs = qs.filter(elderly_layer=layer)
    if tag:
        qs = qs.filter(elderly_special_tags__contains=tag)

    data = [{
        'id': u.id, 'username': u.username, 'age': u.age,
        'layer': u.get_elderly_layer_display() if u.elderly_layer else '',
        'special_tags': json.loads(u.elderly_special_tags) if u.elderly_special_tags else [],
        'borrow_count': u.borrow_records.count(),
        'activity_count': u.activity_joins.count(),
    } for u in qs[:50]]

    return JsonResponse({'count': len(data), 'results': data})


@user_passes_test(lambda u: u.is_staff)
def elderly_stats_api(request):
    """老年分层统计数据 — 论文获得感理论数据支撑"""
    total = User.objects.count()
    elderly_total = User.objects.filter(is_elderly=True).count()
    males = User.objects.filter(is_elderly=True, gender='M').count()
    females = User.objects.filter(is_elderly=True, gender='F').count()

    # 分层分布
    layers = User.objects.filter(is_elderly=True).values('elderly_layer').annotate(
        c=Count('id')).order_by('elderly_layer')

    # 特殊群体分布
    living_alone = User.objects.filter(
        is_elderly=True, elderly_special_tags__contains='living_alone').count()
    chronic = User.objects.filter(
        is_elderly=True, elderly_special_tags__contains='chronic_disease').count()

    return JsonResponse({
        'total_users': total,
        'elderly_count': elderly_total,
        'elderly_ratio': f'{elderly_total / max(total, 1) * 100:.1f}%',
        'gender': {'male': males, 'female': females},
        'layers': [{'name': l['elderly_layer'], 'count': l['c']} for l in layers],
        'special_groups': {'living_alone': living_alone, 'chronic_disease': chronic},
    })


@user_passes_test(lambda u: u.is_staff)
@require_POST
def refresh_elderly_layers(request):
    """管理员手动刷新所有老年用户分层标签"""
    updated = sum(1 for u in User.objects.all() if u.refresh_elderly_status())
    return JsonResponse({'message': f'已刷新 {updated} 位用户分层状态', 'updated': updated})
