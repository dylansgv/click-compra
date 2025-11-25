#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

from click_compra.users.models import User, SellerProfile
from click_compra.products.models import Product, Category

# Crear vendedor (si no existe)
seller, created = User.objects.get_or_create(
    username='vendedor1',
    defaults={
        'email': 'seller@example.com',
        'role': 'seller'
    }
)
if created:
    seller.set_password('vendedor123')
    seller.save()
    print(f'✅ Vendedor creado: {seller.username}')
else:
    print(f'ℹ️ Vendedor ya existe: {seller.username}')

# Crear perfil de vendedor (rellenar campos obligatorios)
seller_profile, created = SellerProfile.objects.get_or_create(
    user=seller,
    defaults={
        'empresa_o_nombre': 'Mi Tienda Online',
        'localidad': 'Ciudad Ejemplo',
        'dni': '12345678',
        'edad': 30,
        'telefono': '+541112345678',
        'alias_mercado_pago': 'mi_alias_mp',
        'cbu': '0000000000000000000000',
        'descripcion': 'Vendo productos de calidad',
        'instagram': 'mitienda',
        'facebook': 'facebook.com/mitienda',
        'twitter': 'mitienda_online',
        'tiktok': 'mitienda_online'
    }
)
if created:
    print(f'✅ Perfil vendedor creado: {seller_profile.empresa_o_nombre}')
else:
    print(f'ℹ️ Perfil vendedor ya existe para: {seller_profile.user.username}')

# Crear categoría
cat, created = Category.objects.get_or_create(nombre='Electrónica')
print(f'✅ Categoría: {cat.nombre}')

# Crear producto
prod = Product.objects.create(
    nombre='Laptop Gaming',
    descripcion='Laptop potente para juegos y trabajo',
    precio=1200.00,
    stock=5,
    vendedor=seller,
    categoria=cat
)
print(f'✅ Producto creado: {prod.nombre} - ${prod.precio}')

# Crear comprador (si no existe)
buyer, created = User.objects.get_or_create(
    username='comprador1',
    defaults={
        'email': 'buyer@example.com',
        'role': 'buyer'
    }
)
if created:
    buyer.set_password('comprador123')
    buyer.save()
    print(f'✅ Comprador creado: {buyer.username}')
else:
    print(f'ℹ️ Comprador ya existe: {buyer.username}')

print('\n✅ Datos de prueba creados exitosamente')
