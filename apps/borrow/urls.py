"""借阅模块URL"""
from django.urls import path
from . import views

urlpatterns = [
    # 借书/还书（核心事务操作）
    path('borrow-book/',  views.borrow_book_api,  name='borrow-book'),
    path('return-book/',  views.return_book_api,  name='return-book'),
    path('renew-book/',   views.renew_book_api,   name='renew-book'),

    # 查询
    path('my-borrows/',   views.my_borrows_api,   name='my-borrows'),
    path('overdue-list/', views.overdue_list_api, name='overdue-list'),
    path('overdue-check/', views.batch_check_overdue, name='batch-check-overdue'),

    # 统计
    path('stats/', views.borrow_stats_api, name='borrow-stats'),
]
