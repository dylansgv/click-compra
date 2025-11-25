#!/usr/bin/env python
"""
Script rápido para crear una preference de Mercado Pago usando la configuración y datos de la BD.
Imprime `init_point` si la creación fue exitosa.
"""
import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

from click_compra.products.models import Product, Cart, CartItem
from click_compra.users.models import User
import mercadopago
from django.conf import settings
from django.urls import reverse


def build_and_create_preference(buyer_username='comprador1'):
    try:
        buyer = User.objects.get(username=buyer_username)
    except User.DoesNotExist:
        print(f"Usuario {buyer_username} no existe. Crea un usuario comprador antes de ejecutar este script.")
        return

    # Obtener o crear carrito con un producto de prueba
    cart, _ = Cart.objects.get_or_create(buyer=buyer)
    if not cart.items.exists():
        # Intentar tomar el primer producto activo
        product = Product.objects.filter(activo=True).first()
        if not product:
            print('No hay productos activos. Crea un producto para probar el checkout.')
            return
        CartItem.objects.create(cart=cart, product=product, quantity=1)

    items = []
    for item in cart.items.all():
        items.append({
            'title': item.product.nombre,
            'quantity': item.quantity,
            'currency_id': 'ARS',
            'unit_price': float(item.product.precio),
        })

    sdk = None
    access_token = getattr(settings, 'MERCADO_PAGO_ACCESS_TOKEN', None)
    if not access_token:
        print('MERCADO_PAGO_ACCESS_TOKEN no configurado en settings/.env')
        return

    sdk = mercadopago.SDK(access_token)

    # Construir preference (mismo flujo que checkout view)
    preference_data = {
        'items': items,
        'back_urls': {
            'success': 'http://127.0.0.1:8000/',
            'failure': 'http://127.0.0.1:8000/',
            'pending': 'http://127.0.0.1:8000/',
        },
        'external_reference': 'test-script',
    }
    
    # En desarrollo, agregar notification_url solo si está configurada en .env
    webhook_url = getattr(settings, 'WEBHOOK_URL', None)
    if webhook_url and (settings.DEBUG or not ('127.0.0.1' in webhook_url or 'localhost' in webhook_url)):
        preference_data['notification_url'] = webhook_url

    try:
        resp = sdk.preference().create(preference_data)
        # Imprimir respuesta completa para depuración
        print('Raw response from SDK:')
        print(resp)
        response = resp.get('response') or resp
        init_point = response.get('init_point') or response.get('sandbox_init_point')
        print('Preference created successfully.')
        print('init_point (or sandbox_init_point):', init_point)
        # Opcional: limpiar el carrito local
        # cart.items.all().delete()
    except Exception as e:
        print('Error creating preference:', str(e))


if __name__ == '__main__':
    build_and_create_preference()
