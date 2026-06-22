"""
行为埋点中间件 — 全场景用户行为日志
区分普通浏览 vs 阅读疗愈浏览（论文核心需求）
"""
import time, uuid, re, logging
from .models import BrowseLog

logger = logging.getLogger('behavior')

EXCLUDE_PATHS = ['/admin/', '/static/', '/media/', '/favicon.ico']

THERAPY_PATTERNS = [
    r'/therapy/', r'/reading_therapy/', r'/therapy-activity/',
    r'/therapy-book/', r'/therapy-evaluation/', r'/therapy-feedback/',
    r'/api/therapy/', r'/therapy-eval/',
]


class BehaviorLogMiddleware:
    """全场景行为埋点"""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.time()
        response = self.get_response(request)
        path = request.path

        if any(path.startswith(p) for p in EXCLUDE_PATHS):
            return response
        if request.method not in ('GET', 'POST'):
            return response

        try:
            duration = int((time.time() - start) * 1000)
            self._log(request, response, duration)
        except Exception:
            logger.exception('BehaviorLog failed')

        return response

    def _log(self, request, response, duration_ms):
        user = request.user if request.user.is_authenticated else None
        is_elderly = user.is_elderly if user else False
        layer = user.elderly_layer if user and is_elderly else ''

        # 设备检测
        ua = request.META.get('HTTP_USER_AGENT', '').lower()
        device = 'pc'
        if any(k in ua for k in ['mobile', 'android', 'iphone']):
            device = 'mobile'
        elif 'ipad' in ua or 'tablet' in ua:
            device = 'tablet'

        # 内容识别
        content_type, content_id, action = self._detect(request)

        # 疗愈相关判断
        is_therapy = any(re.search(p, request.path) for p in THERAPY_PATTERNS)

        BrowseLog.objects.create(
            user=user,
            session_key=request.session.session_key or '',
            visitor_id=request.COOKIES.get('visitor_id', str(uuid.uuid4())[:12]),
            path=request.path,
            full_url=request.build_absolute_uri()[:2000],
            method=request.method,
            referer=request.META.get('HTTP_REFERER', '')[:2000],
            ip_address=self._get_ip(request),
            user_agent=ua[:1000],
            is_elderly_user=is_elderly,
            elderly_layer_snapshot=layer,
            device_type=device,
            action=action,
            content_type=content_type,
            content_id=content_id,
            is_therapy_related=is_therapy,
            status_code=response.status_code,
            duration_ms=duration_ms,
        )

    def _detect(self, request):
        """从URL自动识别内容类型和用户行为"""
        path = request.path
        method = request.method

        # 文章详情
        m = re.search(r'/articles?/(\d+)', path)
        if m:
            return ('article', int(m.group(1)),
                    'article_read' if '/increment-view' in path else 'page_view')

        # 图书详情
        m = re.search(r'/books?/(\d+)', path)
        if m:
            return ('book', int(m.group(1)), 'book_view')

        # 借阅
        if '/borrow-book' in path:
            return ('book', None, 'borrow')
        if '/return-book' in path:
            return ('book', None, 'return')

        # 疗愈活动
        m = re.search(r'/therapy-activity/(\d+)', path)
        if m:
            return ('therapy_activity', int(m.group(1)),
                    'therapy_activity' if method == 'POST' else 'therapy_view')

        # 疗愈评测
        if '/therapy-evaluation' in path or '/therapy-eval' in path:
            return ('therapy_activity', None,
                    'therapy_assess' if method == 'POST' else 'therapy_feedback')

        # 搜索
        if 'search' in request.META.get('QUERY_STRING', ''):
            return ('search', None, 'search')

        # 首页
        if path in ('/', '/home/', '/home'):
            return ('homepage', None, 'page_view')

        return ('other', None, 'page_view')

    def _get_ip(self, request):
        xff = request.META.get('HTTP_X_FORWARDED_FOR')
        return xff.split(',')[0].strip() if xff else request.META.get('REMOTE_ADDR', '')
