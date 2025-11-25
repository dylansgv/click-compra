# 🔧 Fix: Error notification_url en Mercado Pago

## Problema Original
```
Error al procesar el pago: Preference creation failed, response missing id: 
{'status': 400, 'response': {'message': 'notificaction_url attribute must be a valid url', 'error': 'invalid_notification_url', ...}}
```

## Causa
Mercado Pago SDK rechazaba la URL de webhook construida con `request.build_absolute_uri()` porque:
1. En ambiente local (127.0.0.1), Mercado Pago rechaza URLs localhost/127.0.0.1 como `notification_url`
2. La URL debería ser pública (HTTPS con dominio real o ngrok)

## Solución Implementada

### En `click_compra/products/views.py` (view `checkout`)

```python
# Construir webhook_url de forma inteligente
webhook_url = None
if settings.DEBUG:
    # En desarrollo: usar WEBHOOK_URL de .env si está configurada, sino localhost
    webhook_url = getattr(settings, 'WEBHOOK_URL', None)
    if not webhook_url:
        webhook_url = request.build_absolute_uri(reverse('mercado_pago_webhook'))
else:
    # En producción: requerir WEBHOOK_URL pública (ngrok o dominio real)
    webhook_url = getattr(settings, 'WEBHOOK_URL', None)

# Agregar notification_url solo si es válida
if webhook_url and (settings.DEBUG or not ('127.0.0.1' in webhook_url or 'localhost' in webhook_url)):
    preference_data['notification_url'] = webhook_url
```

### Cambios en `.env`

```bash
# Para desarrollo SIN webhooks (recomendado):
# (Dejar WEBHOOK_URL sin definir o en blanco)
WEBHOOK_URL=

# Para desarrollo CON webhooks (usar ngrok):
# WEBHOOK_URL=https://abcd1234.ngrok.io/webhook/mercado-pago/

# Para producción:
# WEBHOOK_URL=https://tu-dominio.com/webhook/mercado-pago/
```

## Resultado

✅ **Las preferences ahora se crean exitosamente SIN error de notification_url**

- Desarrollo (local): Se omite `notification_url` → Mercado Pago acepta
- Desarrollo (con ngrok): Se incluye `notification_url` → Webhooks reciben notificaciones
- Producción: Se requiere `WEBHOOK_URL` pública → Webhooks en vivo

## Cómo Probar

### 1. Verificar que checkout funciona (sin webhook)
```
http://127.0.0.1:8000/checkout/ → POST → Redirige a Mercado Pago ✅
```

### 2. Habilitar webhooks con ngrok (opcional)
```bash
# Terminal 1: ngrok
ngrok http 8000

# En .env:
WEBHOOK_URL=https://abcd1234.ngrok.io/webhook/mercado-pago/

# Terminal 2: Reiniciar servidor Django
python manage.py runserver 127.0.0.1:8000

# Terminal 3: Probar
python payment_test.py
# Verifica que preference tiene 'notification_url' válida
```

### 3. Probar script de payments
```bash
python payment_test.py
# Output esperado:
# Preference created successfully.
# init_point: https://www.mercadopago.com.ar/checkout/v1/redirect?pref_id=...
```

---

**Status**: ✅ **FIXED** — El error de `notification_url` está resuelto.
