# imo/urls.py
from django.conf import settings
from django.conf.urls.static import static

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # App comptes utilisateurs (connexion, dashboard, sliders, etc.)
    path('accounts/', include(('accounts.urls', 'accounts'), namespace='accounts')),

    # App propriétés (page d’accueil et gestion des biens)
    path('', include(('properties.urls', 'properties'), namespace='properties')),
]
# 🔥 Important : pour servir les fichiers média en mode debug
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)