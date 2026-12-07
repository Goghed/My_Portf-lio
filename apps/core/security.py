import logging
from django.core.exceptions import ValidationError

logger = logging.getLogger('security')

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB
MAX_PDF_SIZE = 10 * 1024 * 1024   # 10MB

# Magic bytes for each allowed image format
_IMAGE_SIGNATURES = [
    (b'\xff\xd8\xff', 'jpeg'),
    (b'\x89PNG\r\n\x1a\n', 'png'),
    (b'GIF87a', 'gif'),
    (b'GIF89a', 'gif'),
    (b'RIFF', 'webp'),  # WebP: RIFF????WEBP
]


def _detect_image_type(header: bytes) -> str | None:
    for sig, fmt in _IMAGE_SIGNATURES:
        if header.startswith(sig):
            if fmt == 'webp' and len(header) >= 12 and header[8:12] != b'WEBP':
                continue
            return fmt
    return None


def validate_image_upload(file):
    if file.size > MAX_IMAGE_SIZE:
        raise ValidationError('Imagem muito grande. Máximo 5MB.')
    header = file.read(12)
    file.seek(0)
    detected = _detect_image_type(header)
    if detected is None:
        raise ValidationError('Tipo de arquivo inválido. Use JPG, PNG, GIF ou WebP.')
    ext = '.' + file.name.rsplit('.', 1)[-1].lower() if '.' in file.name else ''
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError('Extensão de arquivo inválida.')


def validate_pdf_upload(file):
    if file.size > MAX_PDF_SIZE:
        raise ValidationError('PDF muito grande. Máximo 10MB.')
    header = file.read(4)
    file.seek(0)
    if header != b'%PDF':
        raise ValidationError('Arquivo inválido. Envie um PDF.')


def validate_ip(ip_str):
    import ipaddress
    try:
        ipaddress.ip_address(ip_str)
        return ip_str
    except ValueError:
        return None


def validate_url(url_str):
    from urllib.parse import urlparse
    try:
        parsed = urlparse(url_str)
        if parsed.scheme in ('http', 'https') and parsed.netloc:
            return url_str[:500]
    except Exception:
        pass
    return ''


def log_admin_action(user, action, model, obj_id=None, extra=None):
    logger.info(
        f'ADMIN_ACTION user={user.username} action={action} model={model} id={obj_id}',
        extra={'user_id': user.id, 'action': action, 'model': model, 'obj_id': obj_id, **(extra or {})}
    )


def log_security_event(event, request, extra=None):
    ip = (
        request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0].strip()
        or request.META.get('REMOTE_ADDR', '')
    )
    logger.warning(
        f'SECURITY_EVENT event={event} ip={ip} path={request.path}',
        extra={'ip': ip, 'path': request.path, 'event': event, **(extra or {})}
    )
