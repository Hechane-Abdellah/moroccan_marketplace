from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.urls import reverse
import os

def product_image_path(instance, filename):
    # Upload to: media/products/user_id/filename
    ext = filename.split('.')[-1]
    # Use timestamp to avoid filename conflicts
    import time
    timestamp = int(time.time())
    filename = f"{timestamp}_{instance.title[:50]}.{ext}"
    return os.path.join('products', str(instance.seller.id), filename)


class Category(models.Model):
    name = models.CharField(_("الاسم"), max_length=100)
    name_ar = models.CharField(_("الاسم بالعربية"), max_length=100)
    icon = models.CharField(_("الأيقونة"), max_length=50, blank=True, default='tag')
    ordering = models.IntegerField(_("الترتيب"), default=0)
    is_active = models.BooleanField(_("نشط"), default=True)
    
    class Meta:
        verbose_name = _("الفئة")
        verbose_name_plural = _("الفئات")
        ordering = ['ordering', 'name']
    
    def __str__(self):
        return self.name_ar
    
    def get_absolute_url(self):
        return reverse('products:list') + f'?category={self.id}'
    
    @property
    def product_count(self):
        return self.product_set.filter(status='active').count()


class City(models.Model):
    # Moroccan cities
    name = models.CharField(_("الاسم"), max_length=100)
    name_ar = models.CharField(_("الاسم بالعربية"), max_length=100)
    code = models.CharField(_("الرمز"), max_length=10, unique=True)
    is_active = models.BooleanField(_("نشط"), default=True)
    
    class Meta:
        verbose_name = _("المدينة")
        verbose_name_plural = _("المدن")
        ordering = ['name_ar']
    
    def __str__(self):
        return self.name_ar
    
    @property
    def product_count(self):
        return self.product_set.filter(status='active').count()


class Product(models.Model):
    STATUS_CHOICES = [
        ('active', _('نشط')),
        ('sold', _('تم البيع')),
        ('inactive', _('غير نشط')),
    ]
    
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='products', verbose_name=_("البائع"))
    title = models.CharField(_("عنوان المنتج"), max_length=200)
    description = models.TextField(_("الوصف"))
    price = models.DecimalField(_("السعر"), max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, verbose_name=_("الفئة"))
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, verbose_name=_("المدينة"))
    status = models.CharField(_("الحالة"), max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Images
    main_image = models.ImageField(_("الصورة الرئيسية"), upload_to=product_image_path)
    image2 = models.ImageField(_("صورة ثانية"), upload_to=product_image_path, blank=True, null=True)
    image3 = models.ImageField(_("صورة ثالثة"), upload_to=product_image_path, blank=True, null=True)
    image4 = models.ImageField(_("صورة رابعة"), upload_to=product_image_path, blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاريخ الإضافة"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("آخر تحديث"))
    views = models.PositiveIntegerField(default=0, verbose_name=_("عدد المشاهدات"))
    
    # Additional fields for better management
    is_featured = models.BooleanField(_("مميز"), default=False)
    expiry_date = models.DateField(_("تاريخ الانتهاء"), null=True, blank=True)
    phone_views = models.PositiveIntegerField(_("مشاهدات الرقم"), default=0)
    
    class Meta:
        verbose_name = _("المنتج")
        verbose_name_plural = _("المنتجات")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at', 'status']),
            models.Index(fields=['category', 'city', 'status']),
            models.Index(fields=['seller', 'status']),
        ]
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('products:detail', kwargs={'product_id': self.id})
    
    def get_price_display(self):
        return f"{self.price:,.2f} درهم"
    
    def get_whatsapp_link(self):
        if self.seller.whatsapp_number:
            phone = self.seller.whatsapp_number
            message = f"مرحبا، أنا مهتم بمنتجك: {self.title}"
            return f"https://wa.me/{phone}?text={message}"
        return None
    
    def increment_views(self):
        """Increment view count"""
        self.views += 1
        self.save(update_fields=['views'])
    
    def increment_phone_views(self):
        """Increment phone view count"""
        self.phone_views += 1
        self.save(update_fields=['phone_views'])
    
    def get_all_images(self):
        """Get all product images"""
        images = []
        if self.main_image:
            images.append(self.main_image)
        if self.image2:
            images.append(self.image2)
        if self.image3:
            images.append(self.image3)
        if self.image4:
            images.append(self.image4)
        return images
    
    def is_expired(self):
        """Check if product is expired"""
        if self.expiry_date:
            from datetime import date
            return date.today() > self.expiry_date
        return False
    
    @property
    def status_display(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)