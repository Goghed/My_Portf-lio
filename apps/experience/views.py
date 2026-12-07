from django.shortcuts import render
from .models import Experience


def experience_list(request):
    experiences = Experience.objects.filter(active=True)
    return render(request, 'experience/list.html', {'experiences': experiences})
