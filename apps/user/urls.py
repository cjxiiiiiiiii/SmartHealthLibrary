"""
用户模块URL — 登录/注册/老年模式切换/个人信息
"""
from django.urls import path
from . import views

urlpatterns = [
    # 老年模式Cookie切换
    path('elderly-mode/toggle/', views.elderly_mode_toggle, name='elderly-mode-toggle'),

    # 管理员：老年用户列表/分层统计
    path('admin/elderly-list/',  views.elderly_list_api,  name='elderly-list'),
    path('admin/elderly-stats/', views.elderly_stats_api, name='elderly-stats'),
    path('admin/refresh-layers/', views.refresh_elderly_layers, name='refresh-layers'),
]
