from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import CustomUser, UserProfile
from .forms import RegisterForm, LoginForm, ProfileForm
from apps.products.models import City, Product
##################################################################
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
import time
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Sum
from django.contrib.sessions.models import Session
from django.utils import timezone
from django.utils.translation import gettext as _
from django.shortcuts import get_object_or_404

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.core.paginator import Paginator
from django.utils.translation import gettext_lazy as _
from .models import CustomUser, UserProfile
from apps.products.models import Product, Category, City
from django.contrib.auth.decorators import login_required
from urllib.parse import quote

def public_profile_view(request, username):
    """Vue pour afficher le profil public d'un utilisateur avec toutes ses informations et produits"""
    
    # Récupérer l'utilisateur
    user = get_object_or_404(CustomUser, username=username)
    
    # Récupérer ou créer le profil
    profile, created = UserProfile.objects.get_or_create(user=user)
    
    # Récupérer les produits actifs de l'utilisateur
    products = Product.objects.filter(
        seller=user, 
        status='active'
    ).order_by('-created_at')
    
    # Statistiques complètes
    total_products = Product.objects.filter(seller=user).count()
    active_products = products.count()
    sold_products = Product.objects.filter(seller=user, status='sold').count()
    total_views = products.aggregate(total_views=Sum('views'))['total_views'] or 0
    
    # Calculer la note moyenne (si vous avez un système de notation)
    # rating = calculate_user_rating(user)  # À remplacer par votre logique de notation
    
    # Produits par catégorie
    products_by_category = Product.objects.filter(
        seller=user, 
        status='active'
    ).values(
        'category__name_ar', 
        'category__id'
    ).annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Produits récents (7 derniers jours)
    seven_days_ago = timezone.now() - timezone.timedelta(days=7)
    recent_products = Product.objects.filter(
        seller=user,
        created_at__gte=seven_days_ago,
        status='active'
    ).order_by('-created_at')[:5]
    
    # Pagination des produits
    paginator = Paginator(products, 12)  # 12 produits par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Vérifier si l'utilisateur connecté est le propriétaire du profil
    is_owner = request.user.is_authenticated and request.user == user
    
    # Informations de contact visibles selon les préférences
    show_contact_info = (
        (profile.show_phone or profile.show_email or profile.show_location) and 
        (not is_owner or request.user.is_staff)
    )
    
    # === AJOUT : LOGIQUE WHATSAPP ===
    
    whatsapp_link = None
    whatsapp_available = False
    
    # Vérifier si WhatsApp est disponible pour ce profil
    if profile.whatsapp_number and profile.whatsapp_number.strip():
        whatsapp_available = True
        
        # Formater le numéro (supprimer les espaces et le +)
        whatsapp_number = profile.whatsapp_number.strip().replace(' ', '').replace('+', '')
        
        # Message par défaut pour WhatsApp
        default_message = f"مرحبا، أنا مهتم بالتواصل معك من خلال منصة السوق المغربي. اسمي: "
        
        if request.user.is_authenticated and not is_owner:
            # Si l'utilisateur est connecté et ce n'est pas son propre profil
            user_name = request.user.get_full_name() or request.user.username
            default_message = f"مرحبا، أنا {user_name} مهتم بالتواصل معك من خلال منصة السوق المغربي"
        elif not request.user.is_authenticated:
            # Si l'utilisateur n'est pas connecté
            default_message = "مرحبا، أنا مهتم بالتواصل معك من خلال منصة السوق المغربي"
        
        # Créer le lien WhatsApp
        encoded_message = quote(default_message)
        whatsapp_link = f"https://wa.me/{whatsapp_number}?text={encoded_message}"
    
    # Message pour le bouton WhatsApp
    whatsapp_button_text = "مراسلة عبر واتساب"
    if not whatsapp_available:
        whatsapp_button_text = "واتساب غير متوفر"
    
    context = {
        # Informations utilisateur
        'user': user,
        'profile': profile,
        
        # Produits
        'products': page_obj,
        'recent_products': recent_products,
        'products_by_category': products_by_category,
        
        # Statistiques
        'total_products': total_products,
        'active_products': active_products,
        'sold_products': sold_products,
        'total_views': total_views,
        'rating': 4.5,  # À remplacer par votre logique de notation
        
        # Métadonnées
        'is_owner': is_owner,
        'show_contact_info': show_contact_info,
        
        # Pour la pagination
        'page_obj': page_obj,
        
        # Pour les formulaires de contact
        'is_authenticated': request.user.is_authenticated,
        
        # === NOUVEAUX CHAMPS WHATSAPP ===
        'whatsapp_available': whatsapp_available,
        'whatsapp_link': whatsapp_link,
        'whatsapp_button_text': whatsapp_button_text,
        'whatsapp_number': profile.whatsapp_number if profile.whatsapp_number else None,
    }
    
    return render(request, 'accounts/public_profile.html', context)

# apps/accounts/views.py
def send_whatsapp_message(request, username):
    """Gérer l'envoi de message WhatsApp"""
    if request.method == 'POST':
        target_user = get_object_or_404(CustomUser, username=username)
        profile = get_object_or_404(UserProfile, user=target_user)
        
        # Vérifier si WhatsApp est disponible
        if not profile.whatsapp_number:
            messages.error(request, 'رقم واتساب غير متوفر لهذا المستخدم')
            return redirect('accounts:public_profile', username=username)
        
        # Récupérer le message du formulaire
        message = request.POST.get('message', '').strip()
        
        # Message par défaut si vide
        if not message:
            if request.user.is_authenticated:
                user_name = request.user.get_full_name() or request.user.username
                message = f"مرحبا، أنا {user_name} مهتم بالتواصل معك من خلال منصة السوق المغربي"
            else:
                message = "مرحبا، أنا مهتم بالتواصل معك من خلال منصة السوق المغربي"
        
        # Formater le numéro WhatsApp
        whatsapp_number = profile.whatsapp_number.strip().replace(' ', '').replace('+', '')
        
        # Créer le lien WhatsApp
        from urllib.parse import quote
        encoded_message = quote(message)
        whatsapp_link = f"https://wa.me/{whatsapp_number}?text={encoded_message}"
        
        # Rediriger vers WhatsApp
        return redirect(whatsapp_link)
    
    # Si GET, rediriger vers le profil
    return redirect('accounts:public_profile', username=username)
# Vue pour contacter le vendeur
@login_required
def contact_seller(request, username):
    """Envoyer un message au vendeur"""
    if request.method == 'POST':
        seller = get_object_or_404(CustomUser, username=username)
        message = request.POST.get('message', '').strip()
        
        if message:
            # Ici, vous pouvez implémenter la logique d'envoi de message
            # Par exemple : créer un message dans une table de messagerie
            # Message.objects.create(sender=request.user, receiver=seller, content=message)
            
            messages.success(request, f"تم إرسال الرسالة إلى {seller.username}")
            return redirect('accounts:public_profile', username=username)
    
    return redirect('accounts:public_profile', username=username)


# Vue pour signaler un utilisateur
@login_required
def report_user(request, username):
    """Signaler un utilisateur"""
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, username=username)
        reason = request.POST.get('reason', '')
        description = request.POST.get('description', '').strip()
        
        if reason and description:
            # Ici, vous pouvez implémenter la logique de signalement
            # Report.objects.create(reporter=request.user, reported_user=user, reason=reason, description=description)
            
            messages.success(request, "تم الإبلاغ عن المستخدم بنجاح")
            return redirect('accounts:public_profile', username=username)
    
    return redirect('accounts:public_profile', username=username)
# Ajouter ces views à la fin du fichier accounts/views.py

@login_required
def change_password(request):
    """Changer le mot de passe"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Mettre à jour la session pour éviter la déconnexion
            update_session_auth_hash(request, user)
            messages.success(request, 'تم تغيير كلمة المرور بنجاح!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'يرجى تصحيح الأخطاء أدناه.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})


@login_required
def delete_account(request):
    """Supprimer le compte utilisateur"""
    if request.method == 'POST':
        # Vérifier le mot de passe
        password = request.POST.get('password')
        if request.user.check_password(password):
            request.user.delete()
            messages.success(request, 'تم حذف حسابك بنجاح.')
            return redirect('core:home')
        else:
            messages.error(request, 'كلمة المرور غير صحيحة.')
    
    return render(request, 'accounts/delete_account.html')


def password_reset(request):
    """Réinitialisation du mot de passe - Étape 1: Email"""
    if request.method == 'POST':
        email = request.POST.get('email')
        # Ici, vous enverriez normalement un email
        # Pour la démo, on simule l'envoi
        messages.success(request, 'تم إرسال رابط استعادة كلمة المرور إلى بريدك الإلكتروني.')
        return redirect('accounts:password_reset_done')
    
    return render(request, 'accounts/password_reset.html')


def password_reset_done(request):
    """Page après envoi du lien de réinitialisation"""
    return render(request, 'accounts/password_reset_done.html')


def password_reset_confirm(request, uidb64, token):
    """Confirmation de réinitialisation"""
    # En production, utiliser les vues de Django
    # Pour la démo, on montre un formulaire simple
    if request.method == 'POST':
        messages.success(request, 'تم تغيير كلمة المرور بنجاح!')
        return redirect('accounts:login')
    
    return render(request, 'accounts/password_reset_confirm.html')


def password_reset_complete(request):
    """Page après réinitialisation réussie"""
    return render(request, 'accounts/password_reset_complete.html')

# === VIEWS BASÉES SUR LES FONCTIONS ===

def register_view(request):
    """Inscription simplifiée avec validation de base"""
    cities = City.objects.filter(is_active=True)
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        
        if form.is_valid():
            try:
                # Créer l'utilisateur
                user = form.save()
                
                # Récupérer la ville
                city = form.cleaned_data.get('city')
                
                # Créer le profil utilisateur avec les données de base
                UserProfile.objects.create(
                    user=user,
                    city=city
                )
                
                messages.success(
                    request, 
                    _("✅ تم إنشاء حسابك بنجاح! يمكنك تسجيل الدخول الآن.")
                )
                
                return redirect('accounts:login')
                
            except Exception as e:
                messages.error(
                    request, 
                    _("حدث خطأ أثناء إنشاء الحساب. يرجى المحاولة مرة أخرى.")
                )
                # Pour le débogage
                print(f"Erreur d'inscription: {e}")
        else:
            # Afficher la première erreur
            for error in form.errors.values():
                messages.error(request, error[0])
                break
    
    else:
        form = RegisterForm()
    
    context = {
        'form': form,
        'cities': cities,
    }
    
    return render(request, 'accounts/register.html', context)
def login_view(request):
    """Connexion utilisateur"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f"مرحباً {user.username}! تم تسجيل الدخول بنجاح.")
            
            # Rediriger vers la page précédente ou l'accueil
            next_url = request.GET.get('next', 'core:home')
            return redirect(next_url)
        else:
            messages.error(request, "اسم المستخدم أو كلمة المرور غير صحيحة")
    
    return render(request, 'accounts/login.html')


def logout_view(request):
    """Déconnexion utilisateur"""
    logout(request)
    messages.success(request, "تم تسجيل الخروج بنجاح")
    return redirect('core:home')


@login_required
def profile_view(request):
    """Gérer le profil utilisateur avec upload de photo"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    cities = City.objects.all()

    # ⚡ Calcul stats produits
    products = request.user.products.all()
    total_products = products.count()
    total_views = products.aggregate(Sum('views'))['views__sum'] or 0

    if request.method == 'POST':
        # Handle AJAX requests
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return handle_ajax_request(request, profile)
        
        # Handle regular form submissions
        return handle_form_submission(request, profile)
    
    context = {
        'profile': profile,
        'cities': cities,
        'total_products': total_products,
        'total_views': total_views,
    }
    
    return render(request, 'accounts/profile.html', context)


def handle_ajax_request(request, profile):
    """Traiter les requêtes AJAX"""
    import json
    from django.http import JsonResponse
    
    action = request.POST.get('action')
    
    if action == 'upload_avatar':
        return handle_avatar_upload(request, profile)
    elif action == 'update_personal_info':
        return update_personal_info(request, profile)
    elif action == 'update_contact_info':
        return update_contact_info(request, profile)
    elif action == 'update_preferences':
        return update_preferences(request, profile)
    
    return JsonResponse({'success': False, 'error': 'Action non reconnue'})

def handle_avatar_upload(request, profile):
    """Gérer l'upload de l'avatar"""
    from django.core.files.base import ContentFile
    import base64
    from PIL import Image
    import io
    
    if 'profile_picture' in request.FILES:
        try:
            # Get the uploaded file
            uploaded_file = request.FILES['profile_picture']
            
            # Validate image
            img = Image.open(uploaded_file)
            img.verify()  # Verify it's a valid image
            
            # Reopen for processing
            img = Image.open(uploaded_file)
            
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            # Resize image to 300x300
            img.thumbnail((300, 300), Image.Resampling.LANCZOS)
            
            # Convert to bytes
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format='JPEG', quality=85)
            img_byte_arr = img_byte_arr.getvalue()
            
            # Save to profile
            profile.profile_picture.save(
                f'avatar_{request.user.id}_{int(time.time())}.jpg',
                ContentFile(img_byte_arr)
            )
            profile.save()
            
            return JsonResponse({
                'success': True,
                'message': 'تم تحديث الصورة الشخصية بنجاح',
                'image_url': profile.profile_picture.url
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'خطأ في معالجة الصورة: {str(e)}'
            })
    
    return JsonResponse({'success': False, 'error': 'لم يتم اختيار صورة'})

def update_personal_info(request, profile):
    """Mettre à jour les informations personnelles"""
    try:
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', user.email)
        profile.bio = request.POST.get('bio', '')
        
        user.save()
        profile.save()
        
        return JsonResponse({
            'success': True,
            'message': 'تم تحديث المعلومات الشخصية بنجاح'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطأ في تحديث المعلومات: {str(e)}'
        })

def update_contact_info(request, profile):
    """Mettre à jour les informations de contact"""
    try:
        user = request.user
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        profile.whatsapp_number = request.POST.get('whatsapp_number', '')
        profile.address = request.POST.get('address', '')
        
        city_id = request.POST.get('city')
        if city_id:
            try:
                city = City.objects.get(id=city_id)
                profile.city = city
            except City.DoesNotExist:
                pass
        
        user.save()
        profile.save()
        
        return JsonResponse({
            'success': True,
            'message': 'تم تحديث معلومات التواصل بنجاح'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطأ في تحديث معلومات التواصل: {str(e)}'
        })

def update_preferences(request, profile):
    """Mettre à jour les préférences"""
    try:
        profile.notify_messages = request.POST.get('notify_messages') == 'on'
        profile.notify_sales = request.POST.get('notify_sales') == 'on'
        profile.notify_promo = request.POST.get('notify_promo') == 'on'
        profile.notify_updates = request.POST.get('notify_updates') == 'on'
        profile.profile_public = request.POST.get('profile_public') == 'on'
        profile.show_phone = request.POST.get('show_phone') == 'on'
        profile.show_email = request.POST.get('show_email') == 'on'
        profile.show_location = request.POST.get('show_location') == 'on'
        profile.language = request.POST.get('language', 'ar')
        profile.currency = request.POST.get('currency', 'MAD')
        
        profile.save()
        
        return JsonResponse({
            'success': True,
            'message': 'تم تحديث الإعدادات بنجاح'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطأ في تحديث الإعدادات: {str(e)}'
        })

def handle_form_submission(request, profile):
    """Gérer les formulaires standards (POST) sans AJAX"""
    # Exemple: update info de base
    user = request.user
    user.first_name = request.POST.get('first_name', user.first_name)
    user.last_name = request.POST.get('last_name', user.last_name)
    profile.bio = request.POST.get('bio', profile.bio)
    profile.save()
    user.save()
    return redirect('accounts:profile')  # redirige après POST

@login_required
def logout_other_devices(request):
    """
    Déconnecte toutes les autres sessions de l'utilisateur, sauf la session actuelle.
    """
    if request.method == 'POST':
        try:
            current_session_key = request.session.session_key
            user_sessions = Session.objects.filter(expire_date__gte=timezone.now())

            # Parcourir toutes les sessions
            for session in user_sessions:
                data = session.get_decoded()
                if data.get('_auth_user_id') == str(request.user.id):
                    # Supprimer les sessions autres que la session actuelle
                    if session.session_key != current_session_key:
                        session.delete()

            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    # Méthode non autorisée
    return JsonResponse({'success': False, 'error': 'Méthode non autorisée'}, status=405)
# === VIEWS BASÉES SUR LES CLASSES ===

class RegisterView(CreateView):
    """Inscription avec classe (alternative)"""
    model = CustomUser
    form_class = RegisterForm
    template_name = 'accounts/register_class.html'
    success_url = reverse_lazy('accounts:login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        # Créer le profil automatiquement
        UserProfile.objects.create(user=self.object)
        messages.success(self.request, "تم إنشاء حسابك بنجاح! يمكنك تسجيل الدخول الآن.")
        return response


class CustomLoginView(LoginView):
    """Connexion avec classe"""
    template_name = 'accounts/login_class.html'
    authentication_form = LoginForm
    
    def get_success_url(self):
        messages.success(self.request, f"مرحباً {self.request.user.username}!")
        return super().get_success_url()


class CustomLogoutView(LogoutView):
    """Déconnexion avec classe"""
    next_page = 'core:home'
    
    def dispatch(self, request, *args, **kwargs):
        messages.success(request, "تم تسجيل الخروج بنجاح")
        return super().dispatch(request, *args, **kwargs)


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Modification du profil avec classe"""
    model = UserProfile
    form_class = ProfileForm
    template_name = 'accounts/profile_update.html'
    success_url = reverse_lazy('accounts:profile')
    
    def get_object(self):
        # Retourner le profil de l'utilisateur connecté
        return self.request.user.userprofile
    
    def form_valid(self, form):
        messages.success(self.request, "تم تحديث الملف الشخصي بنجاح")
        return super().form_valid(form)