import hashlib
import logging
from django.utils import timezone
from .models import PageView

logger = logging.getLogger('security')

EXCLUDED_PATHS = ['/static/', '/media/', '/django-admin/', '/api/v1/analytics/', '/favicon.ico']
EXCLUDED_EXTENSIONS = ['.js', '.css', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff', '.woff2']


def _should_track(path):
    for prefix in EXCLUDED_PATHS:
        if path.startswith(prefix):
            return False
    for ext in EXCLUDED_EXTENSIONS:
        if path.endswith(ext):
            return False
    return True


def _get_session_id(request):
    if not request.session.session_key:
        request.session.create()
    return hashlib.sha256(request.session.session_key.encode()).hexdigest()


def _get_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    ip = forwarded.split(',')[0].strip() if forwarded else request.META.get('REMOTE_ADDR', '')
    # Basic sanity check — reject obviously invalid values
    if len(ip) > 45:
        return ''
    return ip


def _safe_referrer(request):
    ref = request.META.get('HTTP_REFERER', '')[:500]
    # Only keep http/https referrers; drop javascript: and data: URIs
    if ref and not ref.startswith(('http://', 'https://')):
        return ''
    return ref


def _get_device_type(ua_string):
    ua_lower = ua_string.lower()
    if any(x in ua_lower for x in ['mobile', 'android', 'iphone']):
        return 'mobile'
    if 'tablet' in ua_lower or 'ipad' in ua_lower:
        return 'tablet'
    return 'desktop'


def _get_browser(ua_string):
    ua_lower = ua_string.lower()
    if 'chrome' in ua_lower and 'chromium' not in ua_lower and 'edg' not in ua_lower:
        return 'Chrome'
    if 'firefox' in ua_lower:
        return 'Firefox'
    if 'safari' in ua_lower and 'chrome' not in ua_lower:
        return 'Safari'
    if 'edg' in ua_lower:
        return 'Edge'
    if 'opera' in ua_lower or 'opr' in ua_lower:
        return 'Opera'
    return 'Outro'


def _get_os(ua_string):
    ua_lower = ua_string.lower()
    if 'windows' in ua_lower:
        return 'Windows'
    if 'mac os' in ua_lower or 'macos' in ua_lower:
        return 'macOS'
    if 'linux' in ua_lower and 'android' not in ua_lower:
        return 'Linux'
    if 'android' in ua_lower:
        return 'Android'
    if 'ios' in ua_lower or 'iphone' in ua_lower or 'ipad' in ua_lower:
        return 'iOS'
    return 'Outro'


class VisitorTrackingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.method == 'GET' and _should_track(request.path):
            try:
                session_id = _get_session_id(request)
                ua_string = request.META.get('HTTP_USER_AGENT', '')[:500]
                today = timezone.now().date()
                ip = _get_ip(request)

                is_unique = not PageView.objects.filter(
                    session_id=session_id,
                    timestamp__date=today
                ).exists()

                PageView.objects.create(
                    session_id=session_id,
                    path=request.path[:500],
                    ip_address=ip or None,
                    device_type=_get_device_type(ua_string),
                    browser=_get_browser(ua_string),
                    os=_get_os(ua_string),
                    referrer=_safe_referrer(request),
                    user_agent=ua_string,
                    is_unique=is_unique,
                )
            except Exception as exc:
                logger.warning('VisitorTracking error: %s', exc)

        return response
