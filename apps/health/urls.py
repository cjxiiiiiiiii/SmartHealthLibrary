"""健康资讯模块URL"""
from django.urls import path
from . import views

urlpatterns = [
    # 资讯CRUD
    path('articles/',         views.article_list_api,     name='article-list'),
    path('articles/<int:pk>/', views.article_detail_api,  name='article-detail'),
    path('articles/<int:pk>/view/', views.article_increment_view, name='article-view'),
    path('categories/', views.category_list_api, name='category-list'),

    # 老年Feed
    path('elderly-feed/', views.elderly_feed_api, name='elderly-feed'),

    # 疗愈标签过滤
    path('therapy-tagged/', views.therapy_tagged_articles, name='therapy-tagged'),

    # 爬虫触发
    path('crawler/trigger/',   views.trigger_health_crawler, name='health-crawler'),
    path('crawler/therapy/',   views.trigger_therapy_crawler, name='therapy-crawler'),

    # jieba分词重分析
    path('admin/reanalyze-therapy/', views.reanalyze_therapy_tags, name='reanalyze-therapy'),
]
