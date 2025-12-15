from django.contrib import admin
from django.utils.html import format_html
from .models import Product, Category, City

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name_ar', 'name', 'icon', 'ordering', 'is_active', 'product_count']
    list_filter = ['is_active']
    search_fields = ['name_ar', 'name']
    list_editable = ['ordering', 'is_active']
    ordering = ['ordering']

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name_ar', 'name', 'code', 'is_active', 'product_count']
    list_filter = ['is_active']
    search_fields = ['name_ar', 'name', 'code']
    list_editable = ['is_active']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'title', 
        'seller', 
        'category', 
        'city', 
        'price_display', 
        'status_display', 
        'views', 
        'created_at', 
        'main_image_preview'
    ]
    list_filter = ['status', 'category', 'city', 'created_at']
    search_fields = ['title', 'description', 'seller__username']
    readonly_fields = ['views', 'phone_views', 'created_at', 'updated_at']
    fieldsets = (
        ('معلومات المنتج', {
            'fields': ('title', 'description', 'price', 'category', 'city', 'status')
        }),
        ('الصور', {
            'fields': ('main_image', 'image2', 'image3', 'image4')
        }),
        ('المعلومات الإضافية', {
            'fields': ('seller', 'is_featured', 'expiry_date')
        }),
        ('الإحصائيات', {
            'fields': ('views', 'phone_views', 'created_at', 'updated_at')
        }),
    )
    
    def price_display(self, obj):
        return f"{obj.price} درهم"
    price_display.short_description = "السعر"
    
    def status_display(self, obj):
        status_colors = {
            'active': 'success',
            'sold': 'secondary',
            'inactive': 'danger'
        }
        color = status_colors.get(obj.status, 'secondary')
        return format_html(
            '<span class="badge bg-{}">{}</span>',
            color,
            obj.get_status_display()
        )
    status_display.short_description = "الحالة"
    
    def main_image_preview(self, obj):
        if obj.main_image:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover;" />',
                obj.main_image.url
            )
        return "-"
    main_image_preview.short_description = "الصورة"
    
    actions = ['make_active', 'make_inactive', 'make_sold', 'delete_selected']
    
    def make_active(self, request, queryset):
        updated = queryset.update(status='active')
        self.message_user(request, f"تم تفعيل {updated} منتج")
    make_active.short_description = "تفعيل المنتجات المحددة"
    
    def make_inactive(self, request, queryset):
        updated = queryset.update(status='inactive')
        self.message_user(request, f"تم تعطيل {updated} منتج")
    make_inactive.short_description = "تعطيل المنتجات المحددة"
    
    def make_sold(self, request, queryset):
        updated = queryset.update(status='sold')
        self.message_user(request, f"تم وضع {updated} منتج كـ تم البيع")
    make_sold.short_description = "وضع المنتجات كـ تم البيع"