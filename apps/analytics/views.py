from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Count, Avg
from datetime import timedelta, date

from apps.core.models import SiteSettings, ContactMessage
from apps.projects.models import Project
from apps.skills.models import Skill, Certification
from apps.experience.models import Experience
from apps.analytics.models import PageView, DailyStats
from apps.core.security import (
    validate_image_upload, validate_pdf_upload,
    validate_url, log_admin_action,
)

staff_required = user_passes_test(lambda u: u.is_staff, login_url='/entrar/')


@login_required
@staff_required
def admin_panel(request):
    today = timezone.now().date()
    last_30 = today - timedelta(days=30)

    total_views = PageView.objects.filter(timestamp__date__gte=last_30).count()
    unique_visitors = PageView.objects.filter(timestamp__date__gte=last_30, is_unique=True).count()
    today_views = PageView.objects.filter(timestamp__date=today).count()
    unread_messages = ContactMessage.objects.filter(read=False).count()

    daily_data = []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        views = PageView.objects.filter(timestamp__date=d).count()
        uniques = PageView.objects.filter(timestamp__date=d, is_unique=True).count()
        daily_data.append({'date': d.strftime('%d/%m'), 'views': views, 'uniques': uniques})

    top_pages = (
        PageView.objects.filter(timestamp__date__gte=last_30)
        .values('path')
        .annotate(count=Count('id'))
        .order_by('-count')[:8]
    )

    devices = (
        PageView.objects.filter(timestamp__date__gte=last_30)
        .values('device_type')
        .annotate(count=Count('id'))
    )

    countries = (
        PageView.objects.filter(timestamp__date__gte=last_30)
        .exclude(country='')
        .values('country')
        .annotate(count=Count('id'))
        .order_by('-count')[:10]
    )

    browsers = (
        PageView.objects.filter(timestamp__date__gte=last_30)
        .values('browser')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    recent_views = PageView.objects.select_related().order_by('-timestamp')[:20]

    context = {
        'total_views': total_views,
        'unique_visitors': unique_visitors,
        'today_views': today_views,
        'unread_messages': unread_messages,
        'daily_data': daily_data,
        'top_pages': top_pages,
        'devices': list(devices),
        'countries': list(countries),
        'browsers': list(browsers),
        'recent_views': recent_views,
        'section': 'dashboard',
    }
    return render(request, 'admin_panel/dashboard.html', context)


@login_required
@staff_required
def admin_profile(request):
    site = SiteSettings.get_settings()
    if request.method == 'POST':
        for field in ['owner_name', 'professional_title', 'professional_title_en', 'professional_title_es',
                      'bio', 'bio_en', 'bio_es', 'city', 'email', 'phone', 'meta_description']:
            val = request.POST.get(field)
            if val is not None:
                setattr(site, field, val[:5000] if 'bio' in field else val[:1000])
        for url_field in ['github_url', 'linkedin_url']:
            raw = request.POST.get(url_field, '')
            setattr(site, url_field, validate_url(raw))
        site.available_for_work = 'available_for_work' in request.POST
        if 'profile_photo' in request.FILES:
            try:
                validate_image_upload(request.FILES['profile_photo'])
                site.profile_photo = request.FILES['profile_photo']
            except ValidationError as e:
                return JsonResponse({'ok': False, 'error': str(e)}, status=400)
        if 'cv_file' in request.FILES:
            try:
                validate_pdf_upload(request.FILES['cv_file'])
                site.cv_file = request.FILES['cv_file']
            except ValidationError as e:
                return JsonResponse({'ok': False, 'error': str(e)}, status=400)
        site.save()
        log_admin_action(request.user, 'update', 'SiteSettings', site.pk)
        return JsonResponse({'ok': True})
    return render(request, 'admin_panel/profile.html', {'site': site, 'section': 'profile'})


@login_required
@staff_required
def admin_projects(request):
    projects = Project.objects.all()
    return render(request, 'admin_panel/projects.html', {'projects': projects, 'section': 'projects'})


@login_required
@staff_required
def admin_project_save(request, pk=None):
    if pk:
        project = get_object_or_404(Project, pk=pk)
    else:
        project = Project()

    project.title = request.POST.get('title', '')[:200]
    project.slug = request.POST.get('slug', '')[:200]
    project.category = request.POST.get('category', 'web')[:50]
    project.short_description = request.POST.get('short_description', '')[:500]
    project.description = request.POST.get('description', '')
    project.tech_stack = request.POST.get('tech_stack', '')[:500]
    project.github_url = validate_url(request.POST.get('github_url', ''))
    project.live_url = validate_url(request.POST.get('live_url', ''))
    project.featured = 'featured' in request.POST
    project.active = 'active' in request.POST
    try:
        project.order = int(request.POST.get('order', 0))
    except (ValueError, TypeError):
        project.order = 0
    if 'thumbnail' in request.FILES:
        try:
            validate_image_upload(request.FILES['thumbnail'])
            project.thumbnail = request.FILES['thumbnail']
        except ValidationError as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)
    project.save()
    log_admin_action(request.user, 'save', 'Project', project.pk)
    return JsonResponse({'ok': True, 'id': project.pk})


@login_required
@staff_required
def admin_skills(request):
    skills = Skill.objects.all()
    certs = Certification.objects.all()
    return render(request, 'admin_panel/skills.html', {'skills': skills, 'certs': certs, 'section': 'skills'})


@login_required
@staff_required
def admin_experience(request):
    experiences = Experience.objects.exclude(type='education')
    return render(request, 'admin_panel/experience.html', {'experiences': experiences, 'section': 'experience'})


@login_required
@staff_required
def admin_education(request):
    educations = Experience.objects.filter(type='education')
    return render(request, 'admin_panel/educacao.html', {'educations': educations, 'section': 'education'})


@login_required
@staff_required
@require_POST
def admin_project_delete(request, pk):
    get_object_or_404(Project, pk=pk).delete()
    log_admin_action(request.user, 'delete', 'Project', pk)
    return JsonResponse({'ok': True})


@login_required
@staff_required
@require_POST
def admin_skill_save(request, pk=None):
    skill = get_object_or_404(Skill, pk=pk) if pk else Skill()
    skill.name = request.POST.get('name', '')[:200]
    try:
        skill.percentage = max(0, min(100, int(request.POST.get('percentage', 80))))
        skill.order = int(request.POST.get('order', 0))
    except (ValueError, TypeError):
        skill.percentage = 80
        skill.order = 0
    skill.color = request.POST.get('color', 'violet')[:50]
    skill.active = 'active' in request.POST
    cat_id = request.POST.get('category')
    try:
        skill.category_id = int(cat_id) if cat_id else None
    except (ValueError, TypeError):
        skill.category_id = None
    skill.save()
    log_admin_action(request.user, 'save', 'Skill', skill.pk)
    return JsonResponse({'ok': True, 'id': skill.pk})


@login_required
@staff_required
@require_POST
def admin_skill_delete(request, pk):
    get_object_or_404(Skill, pk=pk).delete()
    log_admin_action(request.user, 'delete', 'Skill', pk)
    return JsonResponse({'ok': True})


@login_required
@staff_required
@require_POST
def admin_cert_save(request, pk=None):
    cert = get_object_or_404(Certification, pk=pk) if pk else Certification()
    cert.name = request.POST.get('name', '')[:200]
    cert.issuer = request.POST.get('issuer', '')[:200]
    try:
        cert.year = int(request.POST.get('year', 2024))
        cert.order = int(request.POST.get('order', 0))
    except (ValueError, TypeError):
        cert.year = 2024
        cert.order = 0
    cert.credential_url = validate_url(request.POST.get('credential_url', ''))
    cert.badge_color = request.POST.get('badge_color', '#8b5cf6')[:20]
    cert.active = 'active' in request.POST
    if 'badge_image' in request.FILES:
        try:
            validate_image_upload(request.FILES['badge_image'])
            cert.badge_image = request.FILES['badge_image']
        except ValidationError as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)
    if 'certificate_image' in request.FILES:
        try:
            validate_image_upload(request.FILES['certificate_image'])
            cert.certificate_image = request.FILES['certificate_image']
        except ValidationError as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)
    cert.save()
    log_admin_action(request.user, 'save', 'Certification', cert.pk)
    return JsonResponse({'ok': True, 'id': cert.pk})


@login_required
@staff_required
@require_POST
def admin_cert_delete(request, pk):
    get_object_or_404(Certification, pk=pk).delete()
    log_admin_action(request.user, 'delete', 'Certification', pk)
    return JsonResponse({'ok': True})


@login_required
@staff_required
@require_POST
def admin_experience_save(request, pk=None):
    exp = get_object_or_404(Experience, pk=pk) if pk else Experience()
    exp.type = request.POST.get('type', 'work')[:20]
    exp.role = request.POST.get('role', '')[:200]
    exp.company = request.POST.get('company', '')[:200]
    exp.location = request.POST.get('location', '')[:200]
    exp.description = request.POST.get('description', '')
    exp.start_date = request.POST.get('start_date') or None
    end_date = request.POST.get('end_date')
    exp.end_date = end_date if end_date else None
    exp.current = 'current' in request.POST
    exp.color = request.POST.get('color', 'violet')[:50]
    try:
        exp.order = int(request.POST.get('order', 0))
    except (ValueError, TypeError):
        exp.order = 0
    exp.active = 'active' in request.POST
    exp.save()
    log_admin_action(request.user, 'save', 'Experience', exp.pk)
    return JsonResponse({'ok': True, 'id': exp.pk})


@login_required
@staff_required
@require_POST
def admin_experience_delete(request, pk):
    get_object_or_404(Experience, pk=pk).delete()
    log_admin_action(request.user, 'delete', 'Experience', pk)
    return JsonResponse({'ok': True})


@login_required
@staff_required
def admin_messages(request):
    msgs = ContactMessage.objects.all()
    ContactMessage.objects.filter(read=False).update(read=True)
    return render(request, 'admin_panel/messages.html', {'messages': msgs, 'section': 'messages'})
