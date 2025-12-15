from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Pages principales
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('terms/', views.terms, name='terms'),
    path('privacy/', views.privacy, name='privacy'),
    
    # Recherche
    path('search/', views.search_results, name='search'),
    path('advanced-search/', views.advanced_search, name='advanced_search'),
    
    # Pages par catégorie/ville
    path('category/<int:category_id>/', views.category_detail, name='category_detail'),
    path('city/<int:city_id>/', views.city_detail, name='city_detail'),
    
    # Statistiques (admin seulement)
    path('stats/', views.marketplace_stats, name='stats'),
]