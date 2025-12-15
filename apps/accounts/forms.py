from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.utils.translation import gettext_lazy as _
from .models import CustomUser, UserProfile
from apps.products.models import City

class RegisterForm(UserCreationForm):
    """
    Formulaire d'inscription avec numéro de téléphone
    """
    phone_number = forms.CharField(
        label=_("رقم الهاتف"),
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'مثال: 0612345678',
            'dir': 'rtl'
        }),
        help_text=_("رقم الهاتف المغربي (10 أرقام)")
    )
    
    email = forms.EmailField(
        label=_("البريد الإلكتروني"),
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@email.com',
            'dir': 'ltr'
        })
    )
    city = forms.ModelChoiceField(
        queryset=City.objects.filter(is_active=True),
        label=_("المدينة"),
        required=False,
        empty_label=_("اختر مدينتك"),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    password1 = forms.CharField(
        label=_("كلمة المرور"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('أدخل كلمة مرور قوية'),
            'dir': 'rtl'
        })
    )
    
    password2 = forms.CharField(
        label=_("تأكيد كلمة المرور"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('أعد إدخال كلمة المرور'),
            'dir': 'rtl'
        })
    )
    
    class Meta:
        model = CustomUser
        fields = ['username', 'phone_number', 'email', 'city','password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('اسم المستخدم'),
                'dir': 'rtl'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = _("اسم المستخدم")
        self.fields['username'].help_text = _("اسم مستخدم فريد يمكنك استخدامه لتسجيل الدخول")
    
    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        
        # Validation basique du numéro marocain
        if not phone_number:
            raise forms.ValidationError(_("رقم الهاتف مطلوب"))
        
        # Supprimer les espaces et caractères spéciaux
        phone_number = ''.join(filter(str.isdigit, phone_number))
        
        # Vérifier la longueur (10 chiffres pour le Maroc)
        if len(phone_number) != 10:
            raise forms.ValidationError(_("يجب أن يتكون رقم الهاتف من 10 أرقام"))
        
        # Vérifier le préfixe marocain
        if not phone_number.startswith(('06', '07', '05')):
            raise forms.ValidationError(_("رقم الهاتف غير صحيح. يجب أن يبدأ بـ 06 أو 07 أو 05"))
        
        # Vérifier l'unicité
        if CustomUser.objects.filter(phone_number=phone_number).exists():
            raise forms.ValidationError(_("رقم الهاتف مسجل مسبقاً"))
        
        return phone_number
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError(_("البريد الإلكتروني مسجل مسبقاً"))
        return email


class LoginForm(AuthenticationForm):
    """
    Formulaire de connexion personnalisé
    """
    username = forms.CharField(
        label=_("اسم المستخدم أو رقم الهاتف"),
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('اسم المستخدم أو رقم الهاتف'),
            'dir': 'rtl'
        })
    )
    
    password = forms.CharField(
        label=_("كلمة المرور"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('كلمة المرور'),
            'dir': 'rtl'
        })
    )
    
    remember_me = forms.BooleanField(
        label=_("تذكرني"),
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = _("اسم المستخدم أو رقم الهاتف")


class ProfileForm(forms.ModelForm):
    """
    Formulaire de mise à jour du profil
    """
    first_name = forms.CharField(
        label=_("الاسم الأول"),
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('الاسم الأول'),
            'dir': 'rtl'
        })
    )
    
    last_name = forms.CharField(
        label=_("الاسم الأخير"),
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('الاسم الأخير'),
            'dir': 'rtl'
        })
    )
    
    email = forms.EmailField(
        label=_("البريد الإلكتروني"),
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@email.com',
            'dir': 'ltr'
        })
    )
    
    phone_number = forms.CharField(
        label=_("رقم الهاتف"),
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '0612345678',
            'dir': 'ltr'
        })
    )
    
    city = forms.ModelChoiceField(
        label=_("المدينة"),
        queryset=City.objects.all(),
        required=False,
        empty_label=_("اختر المدينة"),
        widget=forms.Select(attrs={
            'class': 'form-select',
            'dir': 'rtl'
        })
    )
    
    whatsapp_number = forms.CharField(
        label=_("رقم واتساب"),
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('رقم واتساب (اختياري)'),
            'dir': 'ltr'
        })
    )
    
    bio = forms.CharField(
        label=_("نبذة عني"),
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': _('أخبرنا المزيد عنك...'),
            'dir': 'rtl'
        })
    )
    
    address = forms.CharField(
        label=_("العنوان"),
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('العنوان الكامل'),
            'dir': 'rtl'
        })
    )
    
    profile_picture = forms.ImageField(
        label=_("الصورة الشخصية"),
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    class Meta:
        model = UserProfile
        fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'city', 'whatsapp_number', 'bio', 'address', 'profile_picture',
            'notify_messages', 'notify_sales', 'notify_promo', 'notify_updates',
            'profile_public', 'show_phone', 'show_email', 'show_location',
            'language', 'currency'
        ]
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
            self.fields['phone_number'].initial = self.instance.user.phone_number
        
        # Personnalisation des champs de préférences
        self.fields['notify_messages'].widget = forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'role': 'switch'
        })
        self.fields['notify_sales'].widget = forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'role': 'switch'
        })
        self.fields['notify_promo'].widget = forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'role': 'switch'
        })
        self.fields['notify_updates'].widget = forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'role': 'switch'
        })
        self.fields['profile_public'].widget = forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'role': 'switch'
        })
        self.fields['show_phone'].widget = forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'role': 'switch'
        })
        self.fields['show_email'].widget = forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'role': 'switch'
        })
        self.fields['show_location'].widget = forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'role': 'switch'
        })
        
        self.fields['language'].widget = forms.Select(attrs={
            'class': 'form-select',
            'dir': 'rtl'
        })
        self.fields['currency'].widget = forms.Select(attrs={
            'class': 'form-select',
            'dir': 'rtl'
        })
    
    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        
        if not phone_number:
            raise forms.ValidationError(_("رقم الهاتف مطلوب"))
        
        # Supprimer les espaces et caractères spéciaux
        phone_number = ''.join(filter(str.isdigit, phone_number))
        
        # Vérifier la longueur
        if len(phone_number) != 10:
            raise forms.ValidationError(_("يجب أن يتكون رقم الهاتف من 10 أرقام"))
        
        # Vérifier le préfixe marocain
        if not phone_number.startswith(('06', '07', '05')):
            raise forms.ValidationError(_("رقم الهاتف غير صحيح. يجب أن يبدأ بـ 06 أو 07 أو 05"))
        
        # Vérifier l'unicité (sauf pour l'utilisateur actuel)
        if self.user and CustomUser.objects.filter(phone_number=phone_number).exclude(id=self.user.id).exists():
            raise forms.ValidationError(_("رقم الهاتف مسجل مسبقاً"))
        
        return phone_number
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        if self.user and CustomUser.objects.filter(email=email).exclude(id=self.user.id).exists():
            raise forms.ValidationError(_("البريد الإلكتروني مسجل مسبقاً"))
        
        return email
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        
        if self.user:
            self.user.first_name = self.cleaned_data['first_name']
            self.user.last_name = self.cleaned_data['last_name']
            self.user.email = self.cleaned_data['email']
            self.user.phone_number = self.cleaned_data['phone_number']
            
            if commit:
                self.user.save()
                profile.save()
        
        return profile


class CustomPasswordChangeForm(PasswordChangeForm):
    """
    Formulaire personnalisé pour changer le mot de passe
    """
    old_password = forms.CharField(
        label=_("كلمة المرور الحالية"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('كلمة المرور الحالية'),
            'dir': 'rtl'
        })
    )
    
    new_password1 = forms.CharField(
        label=_("كلمة المرور الجديدة"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('كلمة المرور الجديدة'),
            'dir': 'rtl'
        })
    )
    
    new_password2 = forms.CharField(
        label=_("تأكيد كلمة المرور الجديدة"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('تأكيد كلمة المرور الجديدة'),
            'dir': 'rtl'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personnaliser les messages d'aide
        self.fields['new_password1'].help_text = _("""
        يجب أن تحتوي كلمة المرور على:
        • 8 أحرف على الأقل
        • مزيج من الحروف والأرقام
        • أحرف خاصة إن أمكن
        """)


class DeleteAccountForm(forms.Form):
    """
    Formulaire pour supprimer le compte
    """
    password = forms.CharField(
        label=_("كلمة المرور"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('أدخل كلمة المرور للتأكيد'),
            'dir': 'rtl'
        }),
        help_text=_("أدخل كلمة المرور الحالية لتأكيد حذف الحساب")
    )
    
    confirm_delete = forms.BooleanField(
        label=_("أؤكد رغبتي في حذف حسابي"),
        required=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )


class PasswordResetRequestForm(forms.Form):
    """
    Formulaire pour demander la réinitialisation du mot de passe
    """
    email = forms.EmailField(
        label=_("البريد الإلكتروني"),
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@email.com',
            'dir': 'ltr'
        }),
        help_text=_("أدخل البريد الإلكتروني المرتبط بحسابك")
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        # Vérifier si l'email existe dans la base de données
        if not CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError(_("لا يوجد حساب مرتبط بهذا البريد الإلكتروني"))
        
        return email


class SetPasswordForm(forms.Form):
    """
    Formulaire pour définir un nouveau mot de passe
    """
    new_password1 = forms.CharField(
        label=_("كلمة المرور الجديدة"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('كلمة المرور الجديدة'),
            'dir': 'rtl'
        })
    )
    
    new_password2 = forms.CharField(
        label=_("تأكيد كلمة المرور الجديدة"),
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('تأكيد كلمة المرور الجديدة'),
            'dir': 'rtl'
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("new_password1")
        password2 = cleaned_data.get("new_password2")
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError(_("كلمتا المرور غير متطابقتين"))
        
        return cleaned_data


class AvatarUploadForm(forms.ModelForm):
    """
    Formulaire spécialisé pour l'upload d'avatar
    """
    class Meta:
        model = UserProfile
        fields = ['profile_picture']
        widgets = {
            'profile_picture': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'id': 'avatar-upload'
            })
        }


class QuickProfileEditForm(forms.ModelForm):
    """
    Formulaire rapide pour l'édition du profil (AJAX)
    """
    class Meta:
        model = UserProfile
        fields = ['bio', 'city']
        
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': _('أخبرنا المزيد عنك...'),
                'dir': 'rtl'
            }),
            'city': forms.Select(attrs={
                'class': 'form-select',
                'dir': 'rtl'
            })
        }