from apps.products.models import Category, City, Product
from django.db.models import Count
from django.db.models import Q

def marketplace_data(request):
    """Ajoute des données globales à tous les templates"""
    context = {}
    
    # Catégories pour le menu (seulement si pas déjà dans le contexte)
    if 'categories' not in context:
        context['categories'] = Category.objects.all()[:10]  # Limiter à 10
    
    # Villes principales (avec le plus de produits)
    if 'top_cities' not in context:
        context['top_cities'] = City.objects.annotate(
            product_count=Count('product', filter=Q(product__status='active'))
        ).order_by('-product_count')[:8]
    
    # Nombre total de produits actifs
    if 'total_products' not in context:
        context['total_products'] = Product.objects.filter(status='active').count()
    
    # URL courante (pour les liens actifs)
    context['current_path'] = request.path
    
    # Vérifier si l'utilisateur a un profil complet
    if request.user.is_authenticated:
        context['has_complete_profile'] = hasattr(request.user, 'userprofile')
    
    return context