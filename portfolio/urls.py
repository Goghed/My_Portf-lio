from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('projetos/', include('apps.projects.urls')),
    path('skills/', include('apps.skills.urls')),
    path('experiencia/', include('apps.experience.urls')),
    path('admin-panel/', include('apps.analytics.urls')),
    path('api/v1/', include('apps.api.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
