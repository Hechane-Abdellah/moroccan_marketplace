from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Vues basées sur les fonctions
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    
    # Vues basées sur les classes (alternatives)
    path('register/class/', views.RegisterView.as_view(), name='register_class'),
    path('login/class/', views.CustomLoginView.as_view(), name='login_class'),
    path('logout/class/', views.CustomLogoutView.as_view(), name='logout_class'),
    path('profile/update/', views.ProfileUpdateView.as_view(), name='profile_update'),

    # URLs pour la gestion des mots de passe
    path('password/change/', views.change_password, name='change_password'),
    path('password/reset/', views.password_reset, name='password_reset'),
    path('password/reset/done/', views.password_reset_done, name='password_reset_done'),
    path('password/reset/confirm/<uidb64>/<token>/', 
         views.password_reset_confirm, 
         name='password_reset_confirm'),
    path('password/reset/complete/', 
         views.password_reset_complete, 
         name='password_reset_complete'),
    
    # Suppression de compte
    path('delete/', views.delete_account, name='delete_account'),
    path('logout-other-devices/', views.logout_other_devices, name='logout_other_devices'),

        # Profils publics et interactions
    path('profile/<str:username>/', views.public_profile_view, name='public_profile'),
    path('contact/<str:username>/', views.contact_seller, name='contact_seller'),
    path('report/<str:username>/', views.report_user, name='report_user'),
    path('whatsapp/<str:username>/', views.send_whatsapp_message, name='send_whatsapp_message'),
]
