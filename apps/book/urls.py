"""图书模块URL"""
from django.urls import path
from . import views

urlpatterns = [
    # 图书CRUD
    path('list/',     views.book_list_api,    name='book-list'),
    path('<int:pk>/', views.book_detail_api,  name='book-detail'),

    # 分类筛选
    path('by-category/', views.books_by_category, name='books-by-category'),

    # 疗愈书单
    path('therapy/list/', views.therapy_book_list, name='therapy-book-list'),
    path('therapy/recommend/', views.therapy_book_recommend, name='therapy-recommend'),

    # 老年推荐
    path('elderly-recommend/', views.elderly_recommend_books, name='elderly-recommend'),

    # 图书爬虫触发（管理员）
    path('crawler/trigger/', views.trigger_book_crawler, name='book-crawler-trigger'),

    # 数据导出
    path('export/elderly-books/', views.export_elderly_books_excel, name='export-elderly-books'),
]
