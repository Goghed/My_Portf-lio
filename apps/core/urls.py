from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('entrar/', views.login_view, name='login'),
    path('sair/', views.logout_view, name='logout'),
    path('contato/', views.contact_submit, name='contact_submit'),
]
