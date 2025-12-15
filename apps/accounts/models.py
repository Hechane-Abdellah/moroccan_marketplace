from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class CustomUser(AbstractUser):
    phone_number = models.CharField(
        _("رقم الهاتف"),
        max_length=15,
        unique=True,
        help_text=_("رقم الهاتف المغربي (مثال: 0612345678)")
    )
    
    class Meta:
        verbose_name = _("مستخدم")
        verbose_name_plural = _("المستخدمون")
    
    def __str__(self):
        return f"{self.username} ({self.phone_number})"


class UserProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    city = models.ForeignKey('products.City', on_delete=models.SET_NULL, null=True, blank=True)
    whatsapp_number = models.CharField(_("رقم واتساب"), max_length=15, blank=True)
    profile_picture = models.ImageField(_("الصورة الشخصية"), upload_to='profiles/', blank=True)
    bio = models.TextField(_("نبذة عني"), blank=True)
    address = models.CharField(_("العنوان"), max_length=255, blank=True)
    
    # Préférences de notification
    notify_messages = models.BooleanField(_("إشعارات الرسائل"), default=True)
    notify_sales = models.BooleanField(_("إشعارات المبيعات"), default=True)
    notify_promo = models.BooleanField(_("العروض الترويجية"), default=True)
    notify_updates = models.BooleanField(_("تحديثات المنصة"), default=True)
    
    # Paramètres de confidentialité
    profile_public = models.BooleanField(_("الملف الشخصي عام"), default=True)
    show_phone = models.BooleanField(_("إظهار رقم الهاتف"), default=True)
    show_email = models.BooleanField(_("إظهار البريد الإلكتروني"), default=False)
    show_location = models.BooleanField(_("إظهار الموقع"), default=True)
    
    # Langue et devise
    language = models.CharField(_("اللغة"), max_length=10, default='ar', choices=[
        ('ar', 'العربية'),
        ('fr', 'Français'),
        ('en', 'English')
    ])
    currency = models.CharField(_("العملة"), max_length=10, default='MAD', choices=[
        ('MAD', 'درهم مغربي'),
        ('USD', 'دولار أمريكي'),
        ('EUR', 'يورو')
    ])
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _("الملف الشخصي")
        verbose_name_plural = _("الملفات الشخصية")
    
    def __str__(self):
        return f"ملف {self.user.username}"
