"""
全局URL路由 — 智慧健康图书管理系统
路由分层：主页 + 6个业务应用 + Admin
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.http import JsonResponse
from apps.user import views as user_views


def index(request):
    """首页 → 根据用户类型跳转"""
    return redirect('/login/')


def api_root(request):
    """API导航（开发调试用）"""
    return JsonResponse({
        'system': '智慧健康图书管理系统 API',
        'version': '1.0',
        'modules': {
            'users': '/api/users/',
            'books': '/api/books/',
            'borrows': '/api/borrows/',
            'health': '/api/health/',
            'analytics': '/api/analytics/',
            'therapy': '/api/therapy/',
        }
    })


urlpatterns = [
    # 主页
    path('', index, name='index'),

    # 前端页面（顶层路由）
    path('login/',    user_views.login_view,    name='login'),
    path('logout/',   user_views.logout_view,   name='logout'),
    path('register/', user_views.register_view, name='register'),
    path('home/',     user_views.home_view,     name='home'),
    path('profile/',  user_views.profile_view,  name='profile'),

    # 图书/资讯前端页
    path('books/',    user_views.books_page_view, name='books'),
    path('health/',   user_views.health_page_view, name='health'),
    path('stats/',    user_views.stats_page_view, name='stats'),

    # Django Admin
    path('admin/', admin.site.urls),

    # ===== API路由（6个业务应用） =====
    path('api/', api_root, name='api-root'),
    path('api/users/',    include('apps.user.urls')),
    path('api/books/',    include('apps.book.urls')),
    path('api/borrows/',  include('apps.borrow.urls')),
    path('api/health/',   include('apps.health.urls')),
    path('api/analytics/', include('apps.logrecord.urls')),
    path('api/therapy/',  include('apps.reading_therapy.urls')),
]
