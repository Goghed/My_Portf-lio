from django.shortcuts import render
from .models import Skill, SkillCategory, Certification


def skill_list(request):
    categories = SkillCategory.objects.prefetch_related('skills').all()
    certifications = Certification.objects.filter(active=True)
    return render(request, 'skills/list.html', {'categories': categories, 'certifications': certifications})
