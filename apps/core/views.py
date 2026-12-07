from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.http import require_POST

from .models import SiteSettings, ContactMessage
from apps.projects.models import Project
from apps.skills.models import Skill, Certification
from apps.experience.models import Experience


def home(request):
    site = SiteSettings.get_settings()
    projects = Project.objects.filter(active=True, featured=True)[:6]
    skills = Skill.objects.filter(active=True)[:8]
    certifications = Certification.objects.filter(active=True)
    experiences = Experience.objects.filter(active=True).exclude(type='education')[:5]
    educations = Experience.objects.filter(active=True, type='education')

    context = {
        'site': site,
        'projects': projects,
        'skills': skills,
        'certifications': certifications,
        'experiences': experiences,
        'educations': educations,
    }
    return render(request, 'core/home.html', context)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('admin_panel')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and user.is_staff:
            login(request, user)
            return redirect('admin_panel')
        messages.error(request, 'Credenciais inválidas ou sem permissão.')

    return render(request, 'auth/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@require_POST
def contact_submit(request):
    name = request.POST.get('name', '').strip()
    email = request.POST.get('email', '').strip()
    subject = request.POST.get('subject', '').strip()
    message = request.POST.get('message', '').strip()

    if not all([name, email, subject, message]):
        return JsonResponse({'ok': False, 'error': 'Preencha todos os campos.'})

    ContactMessage.objects.create(name=name, email=email, subject=subject, message=message)

    try:
        send_mail(
            f'[Portfólio] {subject} — {name}',
            f'De: {name} <{email}>\n\n{message}',
            settings.DEFAULT_FROM_EMAIL,
            [settings.EMAIL_HOST_USER],
            fail_silently=True,
        )
    except Exception:
        pass

    return JsonResponse({'ok': True})


def context_processors(request):
    return {}
