#!/usr/bin/env python
"""
Test de flujo completo de checkout con carrito poblado
Simula: login → agregar producto → ver carrito → checkout → pago
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

import requests
from django.contrib.auth import get_user_model
from click_compra.products.models import Cart, CartItem, Product

User = get_user_model()

# URL base del servidor
BASE_URL = 'http://127.0.0.1:8000'

# Crear sesión HTTP para mantener cookies
session = requests.Session()

print("=" * 70)
print("TEST: FLUJO COMPLETO DE COMPRA (LOGIN → PRODUCTO → PAGO)")
print("=" * 70)

# 1. Verificar que hay productos disponibles
print("\n1️⃣ Verificando productos disponibles...")
products = Product.objects.filter(activo=True)
if not products.exists():
    print("❌ No hay productos disponibles")
    exit(1)
print(f"✅ {products.count()} productos disponibles")
product_to_buy = products.first()
print(f"   • Comprando: {product_to_buy.nombre} (${product_to_buy.precio})")

# 2. Obtener usuario comprador
print("\n2️⃣ Buscando usuario comprador...")
try:
    buyer = User.objects.get(username='buyer_test')
    print(f"✅ Usuario: {buyer.username}")
except User.DoesNotExist:
    print("❌ Usuario buyer_test no existe")
    exit(1)

# 3. Limpiar carrito anterior
print("\n3️⃣ Limpiando carrito anterior...")
Cart.objects.filter(buyer=buyer).delete()
print("✅ Carrito limpiado")

# 4. Login
print("\n4️⃣ Intentando login como buyer_test...")
login_url = f"{BASE_URL}/login/"
login_data = {
    'username': 'buyer_test',
    'password': 'TestPass123!'
}
r = session.post(login_url, data=login_data, allow_redirects=True)
if r.status_code == 200:
    print("✅ Login exitoso")
else:
    print(f"❌ Login falló: {r.status_code}")
    exit(1)

# 5. Agregar producto al carrito
print(f"\n5️⃣ Agregando {product_to_buy.nombre} al carrito...")
add_to_cart_url = f"{BASE_URL}/cart/add/{product_to_buy.id}/"
r = session.post(add_to_cart_url, data={'quantity': 1}, allow_redirects=True)
if r.status_code == 200:
    print(f"✅ Producto agregado")
    
    # Verificar en DB
    cart = Cart.objects.get(buyer=buyer)
    print(f"   • Carrito: {cart.items.count()} items")
    print(f"   • Total: ${cart.get_total()}")
else:
    print(f"❌ Error agregando producto: {r.status_code}")
    print(r.text[:200])

# 6. Ver carrito
print("\n6️⃣ Accediendo a /cart/...")
cart_url = f"{BASE_URL}/cart/"
r = session.get(cart_url)
if r.status_code == 200:
    print(f"✅ Carrito visible (status {r.status_code})")
else:
    print(f"❌ Error: {r.status_code}")

# 7. Acceder a checkout (GET)
print("\n7️⃣ Accediendo a /checkout/ (GET)...")
checkout_url = f"{BASE_URL}/checkout/"
r = session.get(checkout_url)
if r.status_code == 200:
    print(f"✅ Página de checkout visible")
    if 'Tu Compra' in r.text or 'checkout' in r.text.lower():
        print("   ✓ Template renderizado correctamente")
else:
    print(f"❌ Error: {r.status_code}")
    print(r.text[:300])

# 8. CSRF token
print("\n8️⃣ Extrayendo CSRF token...")
import re
match = re.search(r'name="csrfmiddlewaretoken"\s+value="([^"]+)"', r.text)
if match:
    csrf_token = match.group(1)
    print(f"✅ CSRF token obtenido: {csrf_token[:20]}...")
else:
    print("❌ CSRF token no encontrado, intenta igual")
    csrf_token = session.cookies.get('csrftoken', '')

# 9. POST checkout (crear orden)
print("\n9️⃣ POST /checkout/ para crear orden...")
checkout_data = {
    'csrfmiddlewaretoken': csrf_token
}
r = session.post(checkout_url, data=checkout_data, allow_redirects=False)
print(f"   Status: {r.status_code}")

if r.status_code == 302:
    redirect_url = r.headers.get('Location', '')
    print(f"✅ Redirección 302 a: {redirect_url[:80]}...")
    
    # Verificar que es Mercado Pago
    if 'mercadopago' in redirect_url or 'checkout.mercadopago' in redirect_url:
        print("✅ Redirección apunta a Mercado Pago (¡PAGO LISTO!)")
    elif 'order' in redirect_url:
        print("⚠️ Redirección a orden sin init_point (posible error)")
    else:
        print(f"⚠️ Redirección inesperada: {redirect_url}")
else:
    print(f"❌ Status {r.status_code} (esperaba 302)")
    print(f"   Response: {r.text[:200]}")

print("\n" + "=" * 70)
print("✅ TEST COMPLETADO")
print("=" * 70)
