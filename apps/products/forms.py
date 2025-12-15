from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'title', 'description', 'price', 
            'category', 'city', 'status',
            'main_image', 'image2', 'image3', 'image4'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'عنوان المنتج',
                'autocomplete': 'off'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'وصف مفصل للمنتج',
                'rows': 5,
                'style': 'resize: vertical;'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'السعر بالدرهم',
                'min': '0',
                'step': '0.01'
            }),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'city': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'main_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'image2': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'image3': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'image4': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }
        labels = {
            'title': _('عنوان المنتج *'),
            'description': _('وصف المنتج *'),
            'price': _('السعر (درهم) *'),
            'category': _('الفئة *'),
            'city': _('المدينة *'),
            'status': _('الحالة *'),
            'main_image': _('الصورة الرئيسية *'),
            'image2': _('صورة إضافية'),
            'image3': _('صورة إضافية'),
            'image4': _('صورة إضافية'),
        }
        help_texts = {
            'title': _('اكتب عنواناً واضحاً وجذاباً للمنتج'),
            'description': _('صف المنتج بالتفصيل، أذكر الحالة والمواصفات والمميزات والعيوب'),
            'price': _('السعر بالدرهم المغربي'),
            'main_image': _('الصورة الرئيسية التي ستظهر في نتائج البحث'),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make fields required
        self.fields['title'].required = True
        self.fields['description'].required = True
        self.fields['price'].required = True
        self.fields['category'].required = True
        self.fields['city'].required = True
        self.fields['main_image'].required = True
    
    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price <= 0:
            raise forms.ValidationError("السعر يجب أن يكون أكبر من الصفر")
        if price > 10000000:  # 10 million
            raise forms.ValidationError("السعر كبير جداً")
        return price
    
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title) < 10:
            raise forms.ValidationError("العنوان يجب أن يكون 10 أحرف على الأقل")
        if len(title) > 200:
            raise forms.ValidationError("العنوان يجب أن لا يتجاوز 200 حرف")
        return title
    
    def clean_description(self):
        description = self.cleaned_data.get('description')
        if len(description) < 30:
            raise forms.ValidationError("الوصف يجب أن يكون 30 حرفاً على الأقل")
        if len(description) > 5000:
            raise forms.ValidationError("الوصف يجب أن لا يتجاوز 5000 حرف")
        return description