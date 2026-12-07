from django.urls import path
from . import views

urlpatterns = [
    path('auth/login/', views.api_login, name='api_login'),
    path('profile/', views.api_profile, name='api_profile'),
    path('projects/', views.api_projects, name='api_projects'),
    path('skills/', views.api_skills, name='api_skills'),
    path('experience/', views.api_experience, name='api_experience'),
    path('contact/', views.api_contact, name='api_contact'),
    path('analytics/', views.api_analytics, name='api_analytics'),
    path('messages/', views.api_messages, name='api_messages'),
    path('messages/<int:pk>/read/', views.api_message_read, name='api_message_read'),
]
