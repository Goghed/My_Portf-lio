from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_panel, name='admin_panel'),
    path('perfil/', views.admin_profile, name='admin_profile'),
    path('projetos/', views.admin_projects, name='admin_projects'),
    path('projetos/salvar/', views.admin_project_save, name='admin_project_save'),
    path('projetos/salvar/<int:pk>/', views.admin_project_save, name='admin_project_edit'),
    path('projetos/deletar/<int:pk>/', views.admin_project_delete, name='admin_project_delete'),
    path('skills/', views.admin_skills, name='admin_skills'),
    path('skills/salvar/', views.admin_skill_save, name='admin_skill_save'),
    path('skills/salvar/<int:pk>/', views.admin_skill_save, name='admin_skill_edit'),
    path('skills/deletar/<int:pk>/', views.admin_skill_delete, name='admin_skill_delete'),
    path('skills/cert/salvar/', views.admin_cert_save, name='admin_cert_save'),
    path('skills/cert/salvar/<int:pk>/', views.admin_cert_save, name='admin_cert_edit'),
    path('skills/cert/deletar/<int:pk>/', views.admin_cert_delete, name='admin_cert_delete'),
    path('experiencia/', views.admin_experience, name='admin_experience'),
    path('experiencia/salvar/', views.admin_experience_save, name='admin_experience_save'),
    path('experiencia/salvar/<int:pk>/', views.admin_experience_save, name='admin_experience_edit'),
    path('experiencia/deletar/<int:pk>/', views.admin_experience_delete, name='admin_experience_delete'),
    path('formacao/', views.admin_education, name='admin_education'),
    path('mensagens/', views.admin_messages, name='admin_messages'),
]
