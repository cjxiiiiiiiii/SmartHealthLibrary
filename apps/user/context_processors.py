"""
全局上下文处理器
- overdue_alert_context: 逾期提醒注入所有模板
- elderly_context: 老年模式状态注入所有模板
- user_layer_context: 用户分层标签注入（老年分层细分）
"""
from django.conf import settings
from datetime import date, timedelta


def overdue_alert_context(request):
    """逾期提醒 — 登录用户看到即将逾期/已逾期图书告警"""
    alerts = []
    if hasattr(request, 'user') and request.user.is_authenticated:
        try:
            from apps.borrow.models import BorrowRecord
            today = date.today()
            soon = BorrowRecord.objects.filter(
                user=request.user, status='borrowed',
                due_date__lte=today + timedelta(days=3)
            ).select_related('book')[:5]
            for r in soon:
                days = (r.due_date - today).days
                alerts.append({'type': 'warning', 'msg': f'《{r.book.title}》{days}天后到期，请及时归还'})
            overdue = BorrowRecord.objects.filter(
                user=request.user, status='overdue'
            ).select_related('book')[:5]
            for r in overdue:
                alerts.append({'type': 'danger', 'msg': f'《{r.book.title}》已逾期{r.overdue_days}天，罚金{r.fine_amount}元'})
        except Exception:
            pass
    return {'overdue_alerts': alerts}


def elderly_context(request):
    """
    老年模式上下文 — 所有模板可用 {{ elderly_mode }}
    结合 ElderlyModeMiddleware 自动检测：
    - Cookie中有elderly_mode=1 → True
    - 已登录用户is_elderly=True → True
    """
    cookie_val = request.COOKIES.get(settings.ELDERLY_MODE_COOKIE_NAME, '0')
    is_elderly_mode = cookie_val == '1'

    # 已登录老年用户自动启用
    if (not is_elderly_mode and hasattr(request, 'user')
            and request.user.is_authenticated
            and hasattr(request.user, 'is_elderly')
            and request.user.is_elderly):
        is_elderly_mode = True

    return {
        'elderly_mode': is_elderly_mode,
        'elderly_font_size': '1.5rem' if is_elderly_mode else '1rem',
        'elderly_contrast': 'high' if is_elderly_mode else 'normal',
        'is_elderly_template': is_elderly_mode,
    }


def user_layer_context(request):
    """
    用户分层上下文 — 所有模板可用 {{ user_layer }}
    输出当前用户的老年分层信息（低龄/高龄/超高龄 + 特殊标签）
    刘一鸣获得感理论：精细分层才能精准服务
    """
    layer_info = {
        'is_elderly': False,
        'age': None,
        'layer_label': '',
        'special_tags': [],
        'max_borrow': settings.MAX_BORROW_BOOKS,
        'borrow_days': settings.DEFAULT_BORROW_DAYS,
    }

    if (hasattr(request, 'user') and request.user.is_authenticated):
        user = request.user
        layer_info['is_elderly'] = user.is_elderly
        layer_info['age'] = user.age
        layer_info['layer_label'] = user.get_elderly_layer_display() if user.elderly_layer else ''
        layer_info['max_borrow'] = user.max_borrow_count
        layer_info['borrow_days'] = user.borrow_days

        if user.elderly_special_tags:
            import json
            try:
                layer_info['special_tags'] = json.loads(user.elderly_special_tags)
            except (json.JSONDecodeError, TypeError):
                pass

    return {'user_layer': layer_info}
