"""
老年模式中间件 — 自动检测Cookie和用户状态
设置 request.elderly_mode 供全局使用
"""
from django.conf import settings


class ElderlyModeMiddleware:
    """自动识别老年模式：Cookie检测 + 已登录老年用户自动启用"""

    def __init__(self, get_response):
        self.get_response = get_response
        self.cookie_name = settings.ELDERLY_MODE_COOKIE_NAME

    def __call__(self, request):
        cookie_val = request.COOKIES.get(self.cookie_name, '0')
        request.elderly_mode = cookie_val == '1'

        # 已登录老年用户自动启用老年模式
        if (not request.elderly_mode
                and hasattr(request, 'user')
                and request.user.is_authenticated
                and hasattr(request.user, 'is_elderly')
                and request.user.is_elderly):
            request.elderly_mode = True

        response = self.get_response(request)

        # 确保老年用户Cookie已设置
        if (hasattr(request, 'user')
                and request.user.is_authenticated
                and request.user.is_elderly
                and request.COOKIES.get(self.cookie_name) != '1'):
            response.set_cookie(
                self.cookie_name, '1',
                max_age=settings.ELDERLY_MODE_COOKIE_AGE,
                httponly=False, samesite='Lax',
            )

        return response
