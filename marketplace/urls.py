from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Admin Django (arabe / RTL)
    path('admin/', admin.site.urls),

    # Page d'accueil
    path('', include('apps.core.urls')),

    # Produits
    path('products/', include('apps.products.urls')),

    # Comptes utilisateurs (login / register / logout)
    path('accounts/', include('apps.accounts.urls')),
    path('conversations/', include('conversations.urls')),
]

# Gestion des fichiers media (images produits)
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
