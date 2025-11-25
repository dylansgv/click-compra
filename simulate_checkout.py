#!/usr/bin/env python
"""
Script que simula el flujo completo de checkout.
Reproduce exactamente lo que hace la vista checkout().
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

from click_compra.products.models import Cart, Order, OrderItem
from click_compra.users.models import User
import mercadopago
from django.conf import settings
from django.urls import reverse

print("=" * 70)
print("SIMULACIÓN: FLUJO COMPLETO DE CHECKOUT")
print("=" * 70)

# 1. Obtener comprador y carrito
try:
    buyer = User.objects.get(username='comprador1')
    cart, _ = Cart.objects.get_or_create(buyer=buyer)
    print(f"\n✅ Comprador: {buyer.username}")
    print(f"✅ Carrito ID: {cart.id}")
    print(f"✅ Items en carrito: {cart.items.count()}")
    print(f"✅ Total carrito: ${cart.get_total()}")
except Exception as e:
    print(f"\n❌ Error obteniendo comprador: {e}")
    exit(1)

# 2. Verificar que hay items
if not cart.items.exists():
    print("\n❌ El carrito está vacío. Agregando producto de prueba...")
    from click_compra.products.models import Product
    product = Product.objects.filter(activo=True).first()
    if product:
        from click_compra.products.models import CartItem
        CartItem.objects.create(cart=cart, product=product, quantity=1)
        print(f"   Agregado: {product.nombre}")
    else:
        print("   ❌ No hay productos activos")
        exit(1)

# 3. Crear orden
try:
    order = Order.objects.create(
        buyer=buyer,
        total_price=cart.get_total()
    )
    print(f"\n✅ Orden creada: #{order.id}")
    print(f"   Total: ${order.total_price}")
except Exception as e:
    print(f"\n❌ Error creando orden: {e}")
    exit(1)

# 4. Crear items de orden
try:
    for item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=item.product,
            seller=item.product.vendedor,
            quantity=item.quantity,
            price=item.product.precio
        )
    print(f"✅ Items de orden creados: {order.orderitem_set.count()}")
except Exception as e:
    print(f"❌ Error creando items de orden: {e}")
    exit(1)

# 5. Inicializar cliente Mercado Pago
try:
    sdk = mercadopago.SDK(settings.MERCADO_PAGO_ACCESS_TOKEN)
    print(f"\n✅ SDK Mercado Pago inicializado")
except Exception as e:
    print(f"\n❌ Error inicializando SDK: {e}")
    exit(1)

# 6. Construir preference_data (igual que en la vista)
try:
    webhook_url = None
    if settings.DEBUG:
        webhook_url = getattr(settings, 'WEBHOOK_URL', None)
        # En desarrollo sin ngrok, no agregamos notification_url
    
    preference_data = {
        "items": [
            {
                "title": item.product.nombre,
                "quantity": item.quantity,
                "currency_id": "ARS",
                "unit_price": float(item.product.precio)
            }
            for item in cart.items.all()
        ],
        "back_urls": {
            "success": f"http://127.0.0.1:8000/order/{order.id}/success/",
            "failure": f"http://127.0.0.1:8000/order/{order.id}/failure/",
            "pending": f"http://127.0.0.1:8000/order/{order.id}/pending/"
        },
        "external_reference": str(order.id)
    }
    
    if webhook_url and (settings.DEBUG or not ('127.0.0.1' in webhook_url or 'localhost' in webhook_url)):
        preference_data['notification_url'] = webhook_url
    
    print(f"\n✅ Preference data construida")
    print(f"   Items: {len(preference_data['items'])}")
    print(f"   External Reference: {preference_data['external_reference']}")
except Exception as e:
    print(f"\n❌ Error construyendo preference_data: {e}")
    exit(1)

# 7. Crear preference en Mercado Pago
try:
    response = sdk.preference().create(preference_data)
    print(f"\n✅ Preference creada en Mercado Pago")
    print(f"   Status: {response.get('status')}")
    
    resp_body = response.get('response') or response
    pref_id = resp_body.get('id')
    init_point = resp_body.get('init_point') or resp_body.get('sandbox_init_point')
    
    if not pref_id:
        print(f"\n❌ Error: No se obtuvo ID de preference")
        print(f"   Response: {response}")
        exit(1)
    
    print(f"   Preference ID: {pref_id}")
    print(f"   Init Point: {init_point}")
    
    order.mercado_pago_id = str(pref_id)
    order.save()
    print(f"✅ Orden guardada con mercado_pago_id")
    
except Exception as e:
    print(f"\n❌ Error creando preference: {e}")
    print(f"   Type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    exit(1)

# 8. Limpiar carrito
try:
    cart.items.all().delete()
    print(f"\n✅ Carrito limpiado")
except Exception as e:
    print(f"❌ Error limpiando carrito: {e}")

print("\n" + "=" * 70)
print("✅ CHECKOUT SIMULADO EXITOSAMENTE")
print("=" * 70)
print(f"\nOrden final:")
print(f"  - ID: {order.id}")
print(f"  - Comprador: {order.buyer.username}")
print(f"  - Total: ${order.total_price}")
print(f"  - Mercado Pago ID: {order.mercado_pago_id}")
print(f"  - Status: {order.status}")
print(f"  - Items: {order.orderitem_set.count()}")
print(f"\nPróximo paso: Redirigir a {init_point}")
print("=" * 70)
