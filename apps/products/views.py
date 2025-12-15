from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator

from .models import Product, Category, City
from .forms import ProductForm
from django.http import JsonResponse
from django.db.models import Sum
from django.db.models import Q
from datetime import datetime, timedelta
from django.http import JsonResponse
###count imports
from django.db.models import Count


# === VIEWS PUBLIQUES (ACCESSIBLES SANS LOGIN) ===

def product_list(request):
    """Liste tous les produits actifs (pour recherche/filtrage)"""
    products = Product.objects.filter(status='active').order_by('-created_at')
    
    # Filtres
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    city_id = request.GET.get('city')
    if city_id:
        products = products.filter(city_id=city_id)
    
    price_min = request.GET.get('price_min')
    if price_min:
        products = products.filter(price__gte=price_min)
    
    price_max = request.GET.get('price_max')
    if price_max:
        products = products.filter(price__lte=price_max)
    
    # Recherche par mot-clé
    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(products, 20)  # 20 produits par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Category.objects.all()
    cities = City.objects.all()
    
    context = {
        'products': page_obj,
        'categories': categories,
        'cities': cities,
        'search_query': search_query,
        'selected_category': category_id,
        'selected_city': city_id,
        'price_min': price_min or '',
        'price_max': price_max or '',
    }
    
    return render(request, 'products/product_list.html', context)


def product_detail(request, product_id):
    """Détails d'un produit spécifique"""
    product = get_object_or_404(Product, id=product_id)
    
    # Incrémenter le compteur de vues
    product.views += 1
    product.save(update_fields=['views'])
    
    # Produits similaires (même catégorie et ville)
    related_products = Product.objects.filter(
        category=product.category,
        city=product.city,
        status='active'
    ).exclude(id=product.id).order_by('-created_at')[:4]
    
    context = {
        'product': product,
        'related_products': related_products,
    }
    
    return render(request, 'products/product_detail.html', context)


# === VIEWS PROTÉGÉES (NÉCESSITENT UN LOGIN) ===

@login_required
def my_products(request):
    """Affiche tous les produits de l'utilisateur connecté"""
    products = Product.objects.filter(seller=request.user).order_by('-created_at')
    
    # Filtrer par statut si demandé
    status_filter = request.GET.get('status')
    if status_filter and status_filter != 'all':
        products = products.filter(status=status_filter)
    
    # Calculer les statistiques
    total_products = products.count()
    active_products = products.filter(status='active').count()
    sold_products = products.filter(status='sold').count()
    total_views = products.aggregate(total_views=Sum('views'))['total_views'] or 0
    
    context = {
        'products': products,
        'status_filter': status_filter or 'all',
        'total_products': total_products,
        'active_products': active_products,
        'sold_products': sold_products,
        'total_views': total_views,
    }
    
    return render(request, 'products/my_products.html', context)

@login_required
def create_product(request):
    """Créer un nouveau produit"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            
            messages.success(request, "تم إضافة المنتج بنجاح!")
            return redirect('products:my_products')
    else:
        form = ProductForm()
    
    categories = Category.objects.all()
    cities = City.objects.all()
    
    context = {
        'form': form,
        'categories': categories,
        'cities': cities,
        'action': 'إضافة',
    }
    
    return render(request, 'products/product_form.html', context)


@login_required
def update_product(request, product_id):
    """Modifier un produit existant"""
    product = get_object_or_404(Product, id=product_id, seller=request.user)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث المنتج بنجاح!")
            return redirect('products:my_products')
    else:
        form = ProductForm(instance=product)
    
    categories = Category.objects.all()
    cities = City.objects.all()
    
    context = {
        'form': form,
        'product': product,
        'categories': categories,
        'cities': cities,
        'action': 'تعديل',
    }
    
    return render(request, 'products/product_form.html', context)


@login_required
def delete_product(request, product_id):
    """Supprimer un produit"""
    product = get_object_or_404(Product, id=product_id, seller=request.user)
    
    if request.method == 'POST':
        product.delete()
        messages.success(request, "تم حذف المنتج بنجاح!")
        return redirect('products:my_products')
    
    context = {'product': product}
    return render(request, 'products/confirm_delete.html', context)


@login_required
def change_product_status(request, product_id, new_status):
    """Changer le statut d'un produit (actif/vendu/inactif)"""
    product = get_object_or_404(Product, id=product_id, seller=request.user)
    
    if new_status in ['active', 'sold', 'inactive']:
        product.status = new_status
        product.save()
        
        status_display = dict(Product.STATUS_CHOICES).get(new_status, '')
        messages.success(request, f"تم تغيير حالة المنتج إلى: {status_display}")
    
    return redirect('products:my_products')


# === VIEWS AJAX/SIMPLE ===

def get_cities_by_category(request, category_id):
    """Retourne les villes où il y a des produits dans une catégorie (pour filtres)"""
    cities = City.objects.filter(
        product__category_id=category_id,
        product__status='active'
    ).distinct().values('id', 'name_ar')
    
    return JsonResponse(list(cities), safe=False)


def product_count_by_category(request):
    """Compte le nombre de produits par catégorie (pour statistiques)"""
    from django.db.models import Count
    
    counts = Category.objects.annotate(
        product_count=Count('product', filter=Q(product__status='active'))
    ).values('id', 'name_ar', 'product_count')
    
    return JsonResponse(list(counts), safe=False)

@login_required
def user_product_stats(request):
    """Retourne les statistiques des produits de l'utilisateur"""
    user = request.user
    
    # Statistiques générales
    total_products = user.products.count()
    active_products = user.products.filter(status='active').count()
    sold_products = user.products.filter(status='sold').count()
    inactive_products = user.products.filter(status='inactive').count()
    total_views = user.products.aggregate(total_views=Sum('views'))['total_views'] or 0
    
    # Produits par catégorie
    products_by_category = user.products.values(
        'category__name_ar'
    ).annotate(
        count=Count('id'),
        total_views=Sum('views')
    ).order_by('-count')
    
    # Produits par statut (7 derniers jours)
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_products = user.products.filter(
        created_at__gte=seven_days_ago
    ).values('status').annotate(count=Count('id'))
    
    data = {
        'total_products': total_products,
        'active_products': active_products,
        'sold_products': sold_products,
        'inactive_products': inactive_products,
        'total_views': total_views,
        'products_by_category': list(products_by_category),
        'recent_products': list(recent_products),
    }
    
    return JsonResponse(data)