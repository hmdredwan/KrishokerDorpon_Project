from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Custom admin panel for superuser login and dashboard
    path('', include('pages.urls')),

    # Video browsing for normal users
    path('videos/', include('videos.urls')),

    # Built-in Django admin is still available for developer use at a hidden path.
    path('django-admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)