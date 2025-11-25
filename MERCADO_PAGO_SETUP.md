# Guía de Configuración - Mercado Pago en Click&Compra

## 🔐 Obtener Credenciales de Mercado Pago

### Paso 1: Crear Cuenta en Mercado Pago
1. Visita [Mercado Pago Developers](https://www.mercadopago.com.ar/developers)
2. Crea una cuenta si no tienes una
3. Inicia sesión en tu cuenta

### Paso 2: Acceder al Dashboard de Desarrollador
1. Ve a [Aplicaciones](https://www.mercadopago.com.ar/developers/panel/applications)
2. Haz clic en "Crear nueva aplicación"
3. Selecciona "Integración de pagos" y "Checkout API"
4. Completa los datos de tu aplicación

### Paso 3: Obtener Credenciales
1. En el dashboard, encontrarás:
   - **Access Token** (TEST y PROD)
   - **Public Key** (TEST y PROD)

2. Copia tu **Access Token de PRUEBA** (comienza con `TEST-`)

## 🛠️ Configurar en Django

### Actualizar settings.py

Abre `click_compra/settings.py` y actualiza estas líneas:

```python
# Mercado Pago Configuration
MERCADO_PAGO_ACCESS_TOKEN = 'TEST-your-access-token-here'  # ← Reemplaza aquí
MERCADO_PAGO_PUBLIC_KEY = 'TEST-your-public-key-here'      # ← Reemplaza aquí
```

Reemplaza:
- `TEST-your-access-token-here` con tu **Access Token de PRUEBA**
- `TEST-your-public-key-here` con tu **Public Key de PRUEBA**

### Ejemplo de Configuración (TEST)
```python
MERCADO_PAGO_ACCESS_TOKEN = 'TEST-1234567890abcdefg'
MERCADO_PAGO_PUBLIC_KEY = 'TEST-9876543210fedcba'
```

## 🧪 Modo de Prueba (TEST)

Durante el desarrollo, usarás las credenciales de PRUEBA. Mercado Pago proporciona tarjetas de prueba:

### Tarjetas de Prueba Disponibles:

| Tipo | Número | CVV | Vencimiento |
|------|--------|-----|-------------|
| VISA | 4111 1111 1111 1111 | 123 | 11/25 |
| MASTERCARD | 5555 4444 3333 2222 | 123 | 11/25 |
| AMEX | 3782 822463 10005 | 1234 | 11/25 |

### Pasos para Prueba:
1. Agrega un producto al carrito
2. Ve a "Tu Compra"
3. Haz clic en "Pagar con Mercado Pago"
4. Usarás una tarjeta de prueba arriba
5. Completa el flujo de pago

## 📋 URLs del Sistema

### URLs de Carrito:
- `GET /cart/` - Ver carrito
- `POST /cart/add/<product_id>/` - Agregar producto
- `POST /cart/remove/<item_id>/` - Remover producto
- `GET /checkout/` - Ver resumen de compra
- `POST /checkout/` - Procesar pago con Mercado Pago

### URLs de Orden (Post-Pago):
- `GET /order/<order_id>/success/` - Pago exitoso
- `GET /order/<order_id>/failure/` - Pago rechazado
- `GET /order/<order_id>/pending/` - Pago pendiente
- `POST /webhook/mercado-pago/` - Webhook de confirmación

## 🔄 Flujo de Pago

```
1. Comprador agrega productos al carrito
                    ↓
2. Va a "Tu Compra" (Checkout)
                    ↓
3. Hace clic en "Pagar con Mercado Pago"
                    ↓
4. Sistema crea Orden en base de datos
                    ↓
5. Se redirige a Mercado Pago
                    ↓
6. Usuario completa pago con tarjeta
                    ↓
7. Mercado Pago redirige de vuelta
                    ↓
8. Mostrar estado: Success/Failure/Pending
                    ↓
9. Vendedores reciben notificación
```

## 🔔 Estados de Orden

| Estado | Descripción |
|--------|-------------|
| `pending` | Pendiente de envío (pago recibido) |
| `shipped` | Enviado |
| `delivered` | Entregado |
| `cancelled` | Cancelado |

## 📧 Notificaciones

### Para Compradores:
- Email de confirmación cuando se completa el pago
- Email de actualización de envío desde vendedor

### Para Vendedores:
- Se inicia conversación automática con comprador
- Badge de nueva conversación en navbar
- Notificación para coordinar envío

## 🚀 Ir a Producción

Cuando estés listo para producción:

1. **Cambiar a Credenciales PROD:**
   ```python
   MERCADO_PAGO_ACCESS_TOKEN = 'PROD-your-production-token'
   MERCADO_PAGO_PUBLIC_KEY = 'PROD-your-production-key'
   ```

2. **Variables de Entorno (RECOMENDADO):**
   ```bash
   # En tu .env
   MERCADO_PAGO_ACCESS_TOKEN=PROD-xxxx
   MERCADO_PAGO_PUBLIC_KEY=PROD-xxxx
   ```

3. **En settings.py:**
   ```python
   import os
   from dotenv import load_dotenv
   
   load_dotenv()
   MERCADO_PAGO_ACCESS_TOKEN = os.getenv('MERCADO_PAGO_ACCESS_TOKEN')
   MERCADO_PAGO_PUBLIC_KEY = os.getenv('MERCADO_PAGO_PUBLIC_KEY')
   ```

## 🆘 Solución de Problemas

### Error: "SDK no inicializado"
- Verifica que `MERCADO_PAGO_ACCESS_TOKEN` está configurado en settings.py
- Asegúrate de que el token no tenga espacios en blanco

### Error: "Preference creation failed"
- Revisa que los artículos tengan precios válidos
- Verifica que `currency_id` sea "ARS" o la moneda correcta

### El pago no se procesa
- En modo TEST, usa las tarjetas de prueba proporcionadas
- No intentes usar tarjetas reales en modo TEST

### Webhook no recibe confirmaciones
- Asegúrate de que tu URL es pública (si usas localhost, no funcionará)
- En desarrollo local, puedes usar [ngrok](https://ngrok.com/) para exponer localhost

## 📚 Recursos Útiles

- [Documentación Mercado Pago](https://www.mercadopago.com.ar/developers/es/docs)
- [SDK Python Mercado Pago](https://github.com/mercadopago/sdk-python)
- [Tarjetas de Prueba](https://www.mercadopago.com.ar/developers/es/docs/checkout-api/cards)

## 💡 Consejos Importantes

✅ **DO:**
- Usar credenciales TEST primero
- Guardar tokens en variables de entorno
- Implementar manejo de errores
- Validar montos en backend

❌ **DON'T:**
- Hardcodear tokens en el código
- Usar credenciales PROD en desarrollo
- Compartir credenciales
- Confiar solo en validación del cliente

---

**Última actualización:** 10 de noviembre de 2025
**Estado:** Sistema de pago integrado y listo para pruebas
