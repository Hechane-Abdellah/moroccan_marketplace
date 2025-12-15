from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # Vues publiques
    path('', views.product_list, name='list'),
    path('<int:product_id>/', views.product_detail, name='detail'),
    
    # Vues protégées (nécessitent login)
    path('my-products/', views.my_products, name='my_products'),
    path('create/', views.create_product, name='create'),
    path('update/<int:product_id>/', views.update_product, name='update'),
    path('delete/<int:product_id>/', views.delete_product, name='delete'),
    path('status/<int:product_id>/<str:new_status>/', views.change_product_status, name='change_status'),
    
    # Vues AJAX/API simples
    path('api/cities-by-category/<int:category_id>/', views.get_cities_by_category, name='cities_by_category'),
    path('api/product-counts/', views.product_count_by_category, name='product_counts'),
]