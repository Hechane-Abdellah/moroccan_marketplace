from django.shortcuts import render
from django.views.generic import TemplateView
from django.db.models import Count

from apps.products.models import Product, Category, City
from apps.accounts.models import CustomUser
from django.core.paginator import Paginator
from django.db.models import Q, Min, Max
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect

# === VIEWS DE BASE ===

def home(request):
    """Page d'accueil avec les derniers produits"""
    latest_products = Product.objects.filter(status='active').order_by('-created_at')[:12]
    
    # Produits populaires (plus vus)
    popular_products = Product.objects.filter(status='active').order_by('-views')[:8]
    
    # Catégories avec le plus de produits
    trending_categories = Category.objects.annotate(
        product_count=Count('product', filter=Q(product__status='active'))
    ).order_by('-product_count')[:6]
    
    context = {
        'latest_products': latest_products,
        'popular_products': popular_products,
        'trending_categories': trending_categories,
        'cities': City.objects.all()[:8],  # 8 premières villes
    }
    
    return render(request, 'core/home.html', context)


def about(request):
    """Page À propos"""
    return render(request, 'core/about.html')


def contact(request):
    """Page Contact"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        
        # Ici, vous pourriez envoyer un email ou sauvegarder en base
        messages.success(request, "شكراً لتواصلكم! سنرد عليكم في أقرب وقت.")
        return redirect('core:contact')
    
    return render(request, 'core/contact.html')


def terms(request):
    """Conditions d'utilisation"""
    return render(request, 'core/terms.html')


def privacy(request):
    """Politique de confidentialité"""
    return render(request, 'core/privacy.html')


# === VIEWS DE RECHERCHE AVANCÉE ===

def advanced_search(request):
    """Page de recherche avancée avec tous les filtres"""
    categories = Category.objects.all()
    cities = City.objects.all()
    
    # Récupérer les valeurs min/max de prix pour les filtres
    price_stats = Product.objects.filter(status='active').aggregate(
        min_price=Min('price'),
        max_price=Max('price')
    )
    
    context = {
        'categories': categories,
        'cities': cities,
        'min_price': price_stats['min_price'] or 0,
        'max_price': price_stats['max_price'] or 100000,
    }
    
    return render(request, 'core/advanced_search.html', context)


def search_results(request):
    """Résultats de recherche (similaire à product_list mais avec plus d'options)"""
    products = Product.objects.filter(status='active')
    
    # Appliquer tous les filtres possibles
    filters = {}
    
    # Filtre catégorie
    if 'category' in request.GET and request.GET['category']:
        products = products.filter(category_id=request.GET['category'])
        filters['category'] = request.GET['category']
    
    # Filtre ville
    if 'city' in request.GET and request.GET['city']:
        products = products.filter(city_id=request.GET['city'])
        filters['city'] = request.GET['city']
    
    # Filtre prix
    if 'price_min' in request.GET and request.GET['price_min']:
        products = products.filter(price__gte=request.GET['price_min'])
        filters['price_min'] = request.GET['price_min']
    
    if 'price_max' in request.GET and request.GET['price_max']:
        products = products.filter(price__lte=request.GET['price_max'])
        filters['price_max'] = request.GET['price_max']
    
    # Recherche par mot-clé
    if 'q' in request.GET and request.GET['q']:
        search_query = request.GET['q']
        products = products.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
        filters['q'] = search_query
    
    # Trier les résultats
    sort_by = request.GET.get('sort', '-created_at')
    if sort_by in ['price', '-price', 'created_at', '-created_at', 'views', '-views']:
        products = products.order_by(sort_by)
    
    # Pagination
    paginator = Paginator(products, 24)  # 24 produits par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.all()
    cities = City.objects.all()
    
    context = {
        'products': page_obj,
        'categories': categories,
        'cities': cities,
        'filters': filters,
        'sort_by': sort_by,
        'total_results': products.count(),
    }
    
    return render(request, 'core/search_results.html', context)


# === VIEWS STATISTIQUES ===

def marketplace_stats(request):
    """Statistiques du marché (nombre d'annonces, villes actives, etc.)"""
    if not request.user.is_staff:
        return redirect('core:home')
    
    from django.db.models import Count, Avg, Max, Min
    
    stats = {
        'total_products': Product.objects.count(),
        'active_products': Product.objects.filter(status='active').count(),
        'sold_products': Product.objects.filter(status='sold').count(),
        'total_users': CustomUser.objects.count(),
        
        'products_by_category': Category.objects.annotate(
            count=Count('product')
        ).values('name_ar', 'count'),
        
        'products_by_city': City.objects.annotate(
            count=Count('product')
        ).values('name_ar', 'count').order_by('-count')[:10],
        
        'price_stats': Product.objects.filter(status='active').aggregate(
            avg_price=Avg('price'),
            max_price=Max('price'),
            min_price=Min('price')
        ),
        
        'recent_activity': Product.objects.order_by('-created_at')[:10]
    }
    
    return render(request, 'core/stats.html', {'stats': stats})


# === VIEWS D'ERREUR PERSONNALISÉES ===

def handler404(request, exception):
    """Page 404 personnalisée"""
    return render(request, 'core/404.html', status=404)


def handler500(request):
    """Page 500 personnalisée"""
    return render(request, 'core/500.html', status=500)


def handler403(request, exception):
    """Page 403 personnalisée"""
    return render(request, 'core/403.html', status=403)


def handler400(request, exception):
    """Page 400 personnalisée"""
    return render(request, 'core/400.html', status=400)


# === VIEWS SIMPLES DE CATÉGORIE/VILLE ===

def category_detail(request, category_id):
    """Détails d'une catégorie avec tous ses produits"""
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(
        category=category, 
        status='active'
    ).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'products': page_obj,
        'total_products': products.count(),
    }
    
    return render(request, 'core/category_detail.html', context)


def city_detail(request, city_id):
    """Tous les produits d'une ville spécifique"""
    city = get_object_or_404(City, id=city_id)
    products = Product.objects.filter(
        city=city, 
        status='active'
    ).order_by('-created_at')
    
    # Produits par catégorie dans cette ville
    categories_in_city = Category.objects.filter(
        product__city=city,
        product__status='active'
    ).annotate(
        product_count=Count('product')
    ).distinct()
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'city': city,
        'products': page_obj,
        'categories': categories_in_city,
        'total_products': products.count(),
    }
    
    return render(request, 'core/city_detail.html', context)