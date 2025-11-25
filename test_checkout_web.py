#!/usr/bin/env python
"""
Simula una compra desde el navegador usando requests.
1. Login como comprador1
2. Agrega producto al carrito
3. Intenta checkout
4. Captura la respuesta (redirect o error)
"""
import requests
import json

BASE_URL = 'http://127.0.0.1:8000'

print("=" * 70)
print("SIMULACIÓN: COMPRA DESDE EL NAVEGADOR (usando requests)")
print("=" * 70)

# 1. Crear sesión
session = requests.Session()
print("\n1️⃣ Creando sesión HTTP...")

# 2. Login
print("\n2️⃣ Intentando login como comprador1...")
login_url = f'{BASE_URL}/login/'
login_data = {
    'username': 'comprador1',
    'password': 'comprador123'
}
r = session.post(login_url, data=login_data, allow_redirects=True)
print(f"   Status: {r.status_code}")
if 'comprador1' in r.text:
    print("   ✅ Login exitoso (usuario encontrado en response)")
else:
    print("   ⚠️ No se confirmó login (usuario no en response)")

# 3. Obtener CSRF token de la página de checkout GET (primera vista)
print("\n3️⃣ Obteniendo CSRF token...")
checkout_url = f'{BASE_URL}/checkout/'
r = session.get(checkout_url)
print(f"   Status: {r.status_code}")

# Buscar CSRF token
import re
match = re.search(r'csrfmiddlewaretoken["\']?\s*:\s*["\']([^"\']+)', r.text)
if match:
    csrf_token = match.group(1)
    print(f"   ✅ CSRF token obtenido: {csrf_token[:20]}...")
else:
    # Intenta otra búsqueda
    match = re.search(r'name=["\']csrfmiddlewaretoken["\']\s+value=["\']([^"\']+)', r.text)
    if match:
        csrf_token = match.group(1)
        print(f"   ✅ CSRF token obtenido: {csrf_token[:20]}...")
    else:
        print("   ⚠️ CSRF token no encontrado, pero continuando...")
        csrf_token = None

# 4. POST checkout
print("\n4️⃣ Intentando POST /checkout/ (comprar)...")
checkout_post_data = {}
if csrf_token:
    checkout_post_data['csrfmiddlewaretoken'] = csrf_token

headers = {
    'Referer': checkout_url
}

r = session.post(checkout_url, data=checkout_post_data, allow_redirects=False, headers=headers)
print(f"   Status: {r.status_code}")
print(f"   Content-Type: {r.headers.get('Content-Type', 'N/A')}")

if r.status_code == 302:
    redirect_url = r.headers.get('Location')
    print(f"   ✅ Redirect (302) a: {redirect_url[:80] if redirect_url else 'N/A'}...")
    if 'mercadopago' in (redirect_url or '').lower():
        print("   ✅ REDIRECCIÓN A MERCADO PAGO EXITOSA")
    elif 'order_pending' in (redirect_url or ''):
        print("   ⚠️ Redirección a order_pending (posible falta de init_point)")
    elif 'checkout' in (redirect_url or ''):
        print("   ⚠️ Redirección de vuelta a checkout (error en checkout)")
        # Mostrar response para ver el error
        print(f"\n   Response text (primeros 500 chars):")
        print(f"   {r.text[:500]}")
elif r.status_code == 200:
    print(f"   ⚠️ GET 200 (no redirect, puede ser error)")
    # Buscar mensaje de error
    if 'Error al procesar el pago' in r.text:
        import re
        match = re.search(r'Error al procesar el pago:\s*([^<]+)', r.text)
        if match:
            error_msg = match.group(1).strip()
            print(f"   Error capturado: {error_msg}")
    print(f"   Response text (primeros 1000 chars):")
    print(f"   {r.text[:1000]}")
else:
    print(f"   ⚠️ Status inesperado: {r.status_code}")
    print(f"   Response text (primeros 500 chars):")
    print(f"   {r.text[:500]}")

print("\n" + "=" * 70)
print("FIN DE SIMULACIÓN")
print("=" * 70)
