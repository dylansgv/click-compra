from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, SellerProfile

class BuyerRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'buyer'
        if commit:
            user.save()
        return user

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # add bootstrap class to widgets
        for name, field in self.fields.items():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' form-control').strip()


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['foto_perfil']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'


class SellerRegistrationForm(UserCreationForm):
    empresa_o_nombre = forms.CharField(max_length=100)
    localidad = forms.CharField(max_length=100)
    dni = forms.CharField(max_length=20)
    edad = forms.IntegerField()
    telefono = forms.CharField(max_length=20)
    alias_mercado_pago = forms.CharField(max_length=100)
    cbu = forms.CharField(max_length=100)
    tarjeta = forms.CharField(max_length=100, required=False)
    direccion = forms.CharField(max_length=200, required=False)
    foto_perfil = forms.ImageField(required=False)
    banner = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'seller'
        if commit:
            user.save()
            SellerProfile.objects.create(
                user=user,
                empresa_o_nombre=self.cleaned_data['empresa_o_nombre'],
                localidad=self.cleaned_data['localidad'],
                dni=self.cleaned_data['dni'],
                edad=self.cleaned_data['edad'],
                telefono=self.cleaned_data['telefono'],
                alias_mercado_pago=self.cleaned_data['alias_mercado_pago'],
                cbu=self.cleaned_data['cbu'],
                tarjeta=self.cleaned_data['tarjeta'],
                direccion=self.cleaned_data['direccion'],
                foto_perfil=self.cleaned_data['foto_perfil'],
                banner=self.cleaned_data['banner']
            )
        return user

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' form-control').strip()


class SellerProfileForm(forms.ModelForm):
    class Meta:
        model = SellerProfile
        fields = ['empresa_o_nombre', 'localidad', 'telefono', 'alias_mercado_pago', 'direccion', 'foto_perfil', 'banner', 'descripcion', 'instagram', 'facebook', 'twitter', 'tiktok']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows':4, 'class':'form-control', 'placeholder':'Descripción pública de tu negocio...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            existing = field.widget.attrs.get('class', '')
            # don't override textarea/widget if already set in widgets
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = (existing + ' form-control').strip()