"""
阅读疗法模块URL — 三段式路径完整路由
阶段1：资源筹备 → 疗愈书单、空间、培训
阶段2：活动开展 → 活动列表、报名、签到
阶段3：效果反馈 → 评测提交、回访问卷、效果报告
"""
from django.urls import path
from . import views

urlpatterns = [
    # ===== 阶段1：资源筹备 =====
    path('books/',                    views.therapy_book_list_api,    name='therapy-books'),
    path('books/<int:pk>/',           views.therapy_book_detail_api,  name='therapy-book-detail'),
    path('books/recommend/',          views.therapy_book_recommend_api, name='therapy-book-recommend'),

    # ===== 阶段2：活动开展 =====
    path('activities/',               views.activity_list_api,        name='activity-list'),
    path('activities/<int:pk>/',      views.activity_detail_api,      name='activity-detail'),
    path('activities/register/',      views.activity_register_api,    name='activity-register'),
    path('activities/<int:pk>/signin/', views.activity_signin_api,    name='activity-signin'),
    path('my-activities/',            views.my_activities_api,        name='my-activities'),

    # ===== 阶段3：效果反馈 =====
    path('evaluation/submit/',        views.evaluation_submit_api,    name='evaluation-submit'),
    path('evaluation/history/',       views.evaluation_history_api,   name='evaluation-history'),
    path('evaluation/report/<int:user_id>/', views.evaluation_report_api, name='evaluation-report'),
    path('evaluation/before-after/<int:user_id>/', views.before_after_chart_api, name='before-after-chart'),

    # ===== 个性化推荐 =====
    path('recommend/personalized/',   views.personalized_recommend_api, name='personalized-recommend'),

    # ===== 前端页面 =====
    path('page/',                     views.therapy_page,             name='therapy-page'),
]
