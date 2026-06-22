"""
疗愈资源全局上下文
所有模板可用 {{ therapy_overview }} 获取疗愈模块概况
"""
from apps.reading_therapy.models import TherapyActivity
from apps.book.models import TherapyBook


def therapy_overview(request):
    """疗愈资源概览 — 全局导航用"""
    try:
        active_activities = TherapyActivity.objects.filter(
            status__in=['published', 'ongoing']
        ).count()
        therapy_books = TherapyBook.objects.count()
    except Exception:
        active_activities = 0
        therapy_books = 0

    return {
        'therapy_overview': {
            'active_activities': active_activities,
            'therapy_books': therapy_books,
        }
    }
