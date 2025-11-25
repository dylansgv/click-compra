#!/usr/bin/env python
"""
Script de diagnóstico para el flujo de compra.
Verifica: productos activos, carrito, órdenes, y estado general.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

from click_compra.products.models import Product, Cart, CartItem, Order
from click_compra.users.models import User

print("=" * 60)
print("DIAGNÓSTICO: FLUJO DE COMPRA")
print("=" * 60)

# 1. Usuarios
print("\n📋 USUARIOS:")
users = User.objects.all()
print(f"Total usuarios: {users.count()}")
for u in users:
    print(f"  - {u.username} ({u.email}) - Rol: {u.role}")

# 2. Productos
print("\n📦 PRODUCTOS:")
products = Product.objects.all()
print(f"Total productos: {products.count()}")
active_products = Product.objects.filter(activo=True)
print(f"Productos activos: {active_products.count()}")
for p in active_products[:5]:  # Mostrar primeros 5
    print(f"  - {p.nombre} (${p.precio}) - Stock: {p.stock} - Vendedor: {p.vendedor.username}")

if not active_products.exists():
    print("  ⚠️ NO HAY PRODUCTOS ACTIVOS. Esto podría ser el problema.")

# 3. Carrito del comprador
print("\n🛒 CARRITO (comprador1):")
try:
    buyer = User.objects.get(username='comprador1')
    cart, created = Cart.objects.get_or_create(buyer=buyer)
    print(f"Carrito del usuario {buyer.username}:")
    print(f"  - ID: {cart.id}")
    print(f"  - Items: {cart.items.count()}")
    print(f"  - Total: ${cart.get_total()}")
    for item in cart.items.all():
        print(f"    * {item.product.nombre} x{item.quantity} = ${item.get_subtotal()}")
    
    if cart.items.count() == 0:
        print("  ⚠️ CARRITO VACÍO. El usuario necesita agregar productos.")
except User.DoesNotExist:
    print("  ⚠️ Usuario 'comprador1' no existe.")

# 4. Órdenes
print("\n📮 ÓRDENES:")
orders = Order.objects.all()
print(f"Total órdenes: {orders.count()}")
if orders.exists():
    for order in orders[:3]:  # Últimas 3
        print(f"  - Orden #{order.id} - Comprador: {order.buyer.username} - Total: ${order.total_price} - Status: {order.status}")

# 5. Verificar configuración
print("\n⚙️ CONFIGURACIÓN:")
from django.conf import settings
print(f"DEBUG: {settings.DEBUG}")
print(f"MERCADO_PAGO_ACCESS_TOKEN: {'Configurado ✓' if getattr(settings, 'MERCADO_PAGO_ACCESS_TOKEN', None) else 'NO CONFIGURADO ✗'}")
print(f"WEBHOOK_URL: {getattr(settings, 'WEBHOOK_URL', 'No definida (optional)')}")

print("\n" + "=" * 60)
print("PASOS PARA COMPRAR:")
print("=" * 60)
print("1. Asegúrate de que hay productos activos (ver arriba)")
print("2. Log in como comprador1")
print("3. Agrega un producto al carrito (POST a /add-to-cart/)")
print("4. Verifica que el carrito tiene items (GET /cart/)")
print("5. Haz click en 'Tu Compra' (POST a /checkout/)")
print("6. Deberías ser redirigido a Mercado Pago (init_point)")
print("\nSi el paso 1 falla, necesitas crear productos.")
print("Si el paso 3 falla, revisar permisos (role=buyer).")
print("Si el paso 5 falla, revisar logs del servidor.")
print("=" * 60)
