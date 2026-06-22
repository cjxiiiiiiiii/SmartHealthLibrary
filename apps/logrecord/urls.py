"""
行为日志/统计分析模块URL — ECharts接口 + 数据导出
"""
from django.urls import path
from . import views

urlpatterns = [
    # ECharts可视化接口
    path('charts/dashboard/',         views.dashboard_charts,      name='charts-dashboard'),
    path('charts/borrow-trend/',      views.borrow_trend_charts,   name='charts-borrow'),
    path('charts/age-distribution/',  views.age_distribution_charts, name='charts-age'),
    path('charts/therapy-participation/', views.therapy_participation_charts, name='charts-therapy'),
    path('charts/therapy-mood-compare/',  views.therapy_mood_compare_charts, name='charts-mood'),
    path('charts/hourly-distribution/',   views.hourly_distribution_charts, name='charts-hourly'),
    path('charts/urban-rural/',       views.urban_rural_charts,    name='charts-urban-rural'),
    path('charts/article-category/',  views.article_category_charts, name='charts-article-cat'),
    path('charts/user-summary/',      views.user_activity_summary, name='charts-user-summary'),

    # CSV/Excel数据导出
    path('export/behavior-csv/',       views.export_behavior_csv,   name='export-behavior-csv'),
    path('export/therapy-dataset/',    views.export_therapy_dataset, name='export-therapy-dataset'),
    path('export/elderly-basic/',      views.export_elderly_basic_xls, name='export-elderly-basic'),

    # 用户活跃度
    path('charts/user-activity/',     views.user_activity_charts, name='charts-user-activity'),
]
