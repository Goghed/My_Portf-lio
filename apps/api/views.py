import logging
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.throttling import AnonRateThrottle
from django.contrib.auth import authenticate
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

from apps.core.models import SiteSettings, ContactMessage
from apps.projects.models import Project
from apps.skills.models import Skill, Certification
from apps.experience.models import Experience
from apps.analytics.models import PageView
from apps.core.security import log_security_event
from .serializers import (
    SiteSettingsSerializer, ProjectSerializer, SkillSerializer,
    CertificationSerializer, ExperienceSerializer, ContactMessageSerializer,
    AdminMessageSerializer,
)

logger = logging.getLogger('security')


class LoginRateThrottle(AnonRateThrottle):
    rate = '5/minute'
    scope = 'login'


@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
def api_login(request):
    username = request.data.get('username', '')
    password = request.data.get('password', '')

    if not username or not password:
        return Response({'error': 'Credenciais inválidas'}, status=status.HTTP_401_UNAUTHORIZED)

    user = authenticate(username=username, password=password)
    if user and user.is_staff:
        token, _ = Token.objects.get_or_create(user=user)
        logger.info('API login success: user=%s', username)
        return Response({'token': token.key, 'username': user.username})

    log_security_event('api_login_failed', request, extra={'username': username})
    return Response({'error': 'Credenciais inválidas'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_profile(request):
    site = SiteSettings.get_settings()
    return Response(SiteSettingsSerializer(site, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_projects(request):
    featured_only = request.query_params.get('featured') == '1'
    qs = Project.objects.filter(active=True)
    if featured_only:
        qs = qs.filter(featured=True)
    return Response(ProjectSerializer(qs, many=True, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_skills(request):
    skills = Skill.objects.filter(active=True)
    certs = Certification.objects.filter(active=True)
    return Response({
        'skills': SkillSerializer(skills, many=True).data,
        'certifications': CertificationSerializer(certs, many=True).data,
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def api_experience(request):
    experiences = Experience.objects.filter(active=True)
    return Response(ExperienceSerializer(experiences, many=True).data)


@api_view(['POST'])
@permission_classes([AllowAny])
def api_contact(request):
    serializer = ContactMessageSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'ok': True})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_analytics(request):
    today = timezone.now().date()
    last_30 = today - timedelta(days=30)

    total_views = PageView.objects.filter(timestamp__date__gte=last_30).count()
    unique_visitors = PageView.objects.filter(timestamp__date__gte=last_30, is_unique=True).count()
    today_views = PageView.objects.filter(timestamp__date=today).count()

    daily_data = []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        views = PageView.objects.filter(timestamp__date=d).count()
        uniques = PageView.objects.filter(timestamp__date=d, is_unique=True).count()
        daily_data.append({'date': d.strftime('%d/%m'), 'views': views, 'uniques': uniques})

    devices = list(
        PageView.objects.filter(timestamp__date__gte=last_30)
        .values('device_type').annotate(count=Count('id'))
    )
    top_pages = list(
        PageView.objects.filter(timestamp__date__gte=last_30)
        .values('path').annotate(count=Count('id')).order_by('-count')[:8]
    )
    countries = list(
        PageView.objects.filter(timestamp__date__gte=last_30)
        .exclude(country='').values('country').annotate(count=Count('id')).order_by('-count')[:10]
    )

    return Response({
        'total_views_30d': total_views,
        'unique_visitors_30d': unique_visitors,
        'today_views': today_views,
        'daily_data': daily_data,
        'devices': devices,
        'top_pages': top_pages,
        'countries': countries,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_messages(request):
    if not request.user.is_staff:
        return Response({'error': 'Proibido'}, status=status.HTTP_403_FORBIDDEN)
    msgs = ContactMessage.objects.all().order_by('-created_at')
    return Response(AdminMessageSerializer(msgs, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_message_read(request, pk):
    if not request.user.is_staff:
        return Response({'error': 'Proibido'}, status=status.HTTP_403_FORBIDDEN)
    from django.shortcuts import get_object_or_404
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.read = True
    msg.save(update_fields=['read'])
    return Response({'ok': True})
