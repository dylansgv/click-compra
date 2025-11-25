import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

from django.contrib.auth import get_user_model
from click_compra.products.models import Category, Product, Conversation, Message
from click_compra.users.models import SellerProfile
from django.test import Client

User = get_user_model()

print('Iniciando prueba E2E...')

# Crear/sincronizar usuarios
seller, created = User.objects.get_or_create(username='test_seller', defaults={'email':'seller@example.com'})
if created:
    seller.set_password('testpass')
    seller.role = 'seller'
    seller.save()
    SellerProfile.objects.create(user=seller, empresa_o_nombre='Tienda X', localidad='Ciudad', telefono='123456')
    print('Creado usuario vendedor: test_seller')
else:
    print('Usuario vendedor ya existe')

buyer, created = User.objects.get_or_create(username='test_buyer', defaults={'email':'buyer@example.com'})
if created:
    buyer.set_password('testpass')
    buyer.role = 'buyer'
    buyer.save()
    print('Creado usuario comprador: test_buyer')
else:
    print('Usuario comprador ya existe')

# Crear categoría
cat, created = Category.objects.get_or_create(nombre='General')
if created:
    print('Creada categoría General')
else:
    print('Categoría General ya existe')

client = Client()

# Login vendedor
ok = client.login(username='test_seller', password='testpass')
print('Login vendedor:', ok)

# Acceder dashboard
r = client.get('/seller/dashboard/')
print('/seller/dashboard/ status_code =', r.status_code)

# Editar perfil del vendedor
r = client.post('/seller/edit/', {
    'empresa_o_nombre': 'Tienda X Modificada',
    'localidad': 'Ciudad Nueva',
    'telefono': '999888777',
    'direccion': 'Calle Falsa 123',
    'descripcion': 'Descripción de prueba desde script'
}, follow=True)
print('/seller/edit/ ->', r.status_code, 'redirects:', bool(r.redirect_chain))

# Añadir producto
r = client.post('/product/add/', {
    'categoria': str(cat.id),
    'nombre': 'Producto de prueba',
    'descripcion': 'Descripción larga de prueba',
    'precio': '123.45',
    'stock': '10',
    'activo': 'on'
}, follow=True)
print('/product/add/ ->', r.status_code, 'redirects:', bool(r.redirect_chain))

# Buscar el producto creado
prod = Product.objects.filter(nombre__icontains='Producto de prueba').order_by('-id').first()
if not prod:
    print('ERROR: producto no encontrado')
    sys.exit(1)
print('Producto creado con id:', prod.id)

# Logout vendedor
client.logout()

# Login comprador
ok = client.login(username='test_buyer', password='testpass')
print('Login comprador:', ok)

# Start conversation
r = client.get(f'/product/{prod.id}/contact/', follow=True)
print(f'/product/{prod.id}/contact/ ->', r.status_code, 'redirects:', bool(r.redirect_chain))

# Obtener la conversación
conv = Conversation.objects.filter(product=prod, buyer=buyer, seller=seller).first()
if not conv:
    print('ERROR: conversacion no creada')
    sys.exit(1)
print('Conversación id:', conv.id)

# Enviar mensaje como comprador
r = client.post(f'/conversations/{conv.id}/', {'text': 'Hola vendedor, estoy interesado'}, follow=True)
print(f'POST /conversations/{conv.id}/ ->', r.status_code, 'redirects:', bool(r.redirect_chain))

# Comprobar mensaje en BD
msgs = conv.messages.order_by('created_at')
print('Mensajes en la conversación:', msgs.count())
for m in msgs:
    print('-', m.sender.username, m.text)

print('Prueba E2E finalizada.')
