from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('buyer', 'Comprador'),
        ('seller', 'Vendedor'),
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='buyer')
    email = models.EmailField(unique=True)
    foto_perfil = models.ImageField(upload_to='users/profiles/', blank=True, null=True)

class SellerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    empresa_o_nombre = models.CharField(max_length=100)
    localidad = models.CharField(max_length=100)
    dni = models.CharField(max_length=20)
    edad = models.IntegerField()
    telefono = models.CharField(max_length=20)
    alias_mercado_pago = models.CharField(max_length=100)
    cbu = models.CharField(max_length=100)
    tarjeta = models.CharField(max_length=100, blank=True, null=True)
    direccion = models.CharField(max_length=200, blank=True, null=True)
    foto_perfil = models.ImageField(upload_to='sellers/profiles/', blank=True, null=True)
    banner = models.ImageField(upload_to='sellers/banners/', blank=True, null=True)
    descripcion = models.TextField(blank=True, null=True)
    instagram = models.CharField(max_length=100, blank=True, null=True, help_text='Tu usuario de Instagram (sin @)')
    facebook = models.CharField(max_length=100, blank=True, null=True, help_text='Tu usuario o enlace de Facebook')
    twitter = models.CharField(max_length=100, blank=True, null=True, help_text='Tu usuario de Twitter/X (sin @)')
    tiktok = models.CharField(max_length=100, blank=True, null=True, help_text='Tu usuario de TikTok (sin @)')

    def __str__(self):
        return f"{self.empresa_o_nombre} - {self.user.email}"