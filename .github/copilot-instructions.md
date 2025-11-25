# Instrucciones para Agentes de IA — Click&Compra

Guía concisa para trabajar productivamente en este marketplace Django. Enfoque: patrones únicos, integraciones críticas, workflows y comandos concretos.

## Quick Start

**Instalación & Setup (Windows PowerShell)**
```powershell
pip install -r requirements.txt; pip install mercadopago
python manage.py makemigrations; python manage.py migrate; python manage.py check
python manage.py runserver 127.0.0.1:8000
```

**Validar sistema en background** (si necesitas probar OAuth/webhooks sin bloquear el terminal)
```powershell
python validate_social_login.py
```

---

## Arquitectura: Tres Capas Clave

### 1. **Usuarios** (`click_compra/users/`)
- **Modelo custom**: `User` (extends `AbstractUser`) con campo `role` (buyer/seller) y `foto_perfil` (ImageField)
- **SellerProfile**: OneToOne con User; contiene datos bancarios (CBU, alias Mercado Pago), redes sociales (Instagram, Facebook, Twitter, TikTok), foto + banner
- **Patrón de registro**: `register_buyer()` crea User con role='buyer'; `register_seller()` crea User + SellerProfile con vía `SellerRegistrationForm.save()`
- **Edición de perfiles**: `buyer_profile_edit()` (foto) y `seller_profile_edit()` usan `request.FILES` para ImageField; **siempre incluir `enctype="multipart/form-data"` en templates**

### 2. **Productos & Carrito** (`click_compra/products/`)

**Modelos**:
- `Product`: FK a User (`vendedor`); campos: `nombre`, `descripcion`, `precio`, `imagen`, `stock`, `activo`, `fecha_creacion`
- `Cart` / `CartItem`: OneToOne User (cart), items con quantity; métodos `get_total()`, `get_item_count()`
- `Order` / `OrderItem`: Order FK a User (buyer), OrderItem contiene seller + product + quantity + price; Status: pending → shipped → delivered / cancelled

**Flujo de Compra** (función `checkout`):
1. Obtén o crea `Cart` para el usuario (solo si `role='buyer'`)
2. Itera `cart.items.all()` → crea `Order` + `OrderItem` para cada producto (seller grabado en OrderItem)
3. SDK de Mercado Pago: construye `preference_data` con items, back_urls (success/failure/pending), external_reference = `order.id`
4. Llama `sdk.preference().create(preference_data)` → extrae `preference['response']['id']` y `init_point`
5. Guarda `order.mercado_pago_id = preference_id`; limpia carrito; redirige a `init_point` (URL de Mercado Pago)

**Webhook** (función `mercado_pago_webhook`):
- Endpoint POST `/webhook/mercado-pago/` recibe notificaciones JSON: `{"type": "payment", "data": {"id": <payment_id>}}`
- Verifica firma HMAC (opcional, si `MERCADO_PAGO_WEBHOOK_SECRET` en settings)
- Usa SDK para obtener detalles del pago; busca `Order` por `external_reference` (order.id) o `mercado_pago_id`
- Actualiza `order.status`: "approved"/"paid" → "paid"; "cancelled"/"rejected" → "cancelled"; otros → "pending"
- **Nota**: En dev, ngrok expone tu localhost; URL = `https://<ngrok-id>.ngrok.io/webhook/mercado-pago/` (registrar en dashboard Mercado Pago)

### 3. **Autenticación Social** (`click_compra/social_views.py`, `templates/socialaccount/providers/*`)

**Setup**:
- Django-allauth con providers Google + GitHub
- `Site.domain` debe coincidir exactamente con redirect_uri registrada en Google Cloud / GitHub (ej. `127.0.0.1:8000`)
- `SocialApp` (nombre, client_id, secret) creado por script `create_social_apps.py` desde `.env`

**Flujo de OAuth**:
1. Usuario hace clic en botón social (apunta a `/social/<provider>/start/`)
2. `google_start()` / `github_start()` redirige a `/accounts/<provider>/login/?process=login` (allauth URL)
3. Allauth inicia OAuth → usuario autoriza → vuelve a `/accounts/<provider>/login/callback/`
4. Si `Site.domain` ≠ URI registrada → Error 400 `redirect_uri_mismatch`

**Diagnóstico rápido OAuth**:
```powershell
# Ver Site domain actual
python manage.py shell -c "from django.contrib.sites.models import Site; print(Site.objects.get(id=1).domain)"

# Actualizar (si necesario)
python manage.py shell -c "s=Site.objects.get(id=1); s.domain='127.0.0.1:8000'; s.name=s.domain; s.save()"

# Recrear SocialApps desde .env
python create_social_apps.py
```

---

## Patrones & Convenciones

### Control de Acceso (Ejemplo en `products/views.py`)
```python
@login_required
def edit_product(request, product_id):
    # Solo el vendedor dueño puede editar
    product = get_object_or_404(Product, id=product_id, vendedor=request.user)
    # ... resto de lógica
```
**Regla**: Siempre usar `get_object_or_404()` con filtro de usuario para validar acceso antes de editar/eliminar.

### Formularios con Archivos
```python
# En vistas: recibir request.FILES
if request.method == 'POST':
    form = SellerProfileForm(request.POST, request.FILES, instance=profile)
    
# En templates: SIEMPRE incluir enctype
<form method="post" enctype="multipart/form-data">
```

### Vistas (Function-Based)
- Patrón estándar: `@login_required` + role check + GET render / POST process + redirect
- Usar `messages` framework para feedback: `messages.success(request, '...')`
- Paginación: `Paginator(queryset, 10)` luego `page_obj = paginator.get_page(page)`

### Modelos: Nombres en Español
- Campos de modelo siguen convención: `nombre`, `descripcion`, `precio`, `fecha_creacion`, `vendedor` (FK User)
- SellerProfile: `empresa_o_nombre`, `localidad`, `alias_mercado_pago`, `cbu`

---

## Tareas Comunes

### Añadir campo a User
1. Editar `click_compra/users/models.py` → agregar campo a `User`
2. `python manage.py makemigrations; python manage.py migrate`
3. Si necesario, actualizar `BuyerRegistrationForm` / `UserProfileForm` en `forms.py`
4. Template (`register_buyer.html` o `buyer_profile_edit.html`): incluir campo + `enctype="multipart/form-data"` si ImageField

### Modificar checkout (Mercado Pago)
- Localizar `checkout()` en `click_compra/products/views.py` (línea ~215)
- Cambiar `preference_data` (items, URLs, etc.) según necesidad
- Nota: `external_reference` = `order.id` es clave para mapear webhook → orden

### Debuggear webhook
- En dev: usar ngrok (`ngrok http 8000`) → copiar URL a dashboard Mercado Pago
- En código: logs en `logging.getLogger('click_compra.products.views')` (ver imports)
- Test local: simular POST a `/webhook/mercado-pago/` con JSON `{"type": "payment", "data": {"id": <num>}}`

### Búsqueda y paginación (Ejemplo: seller_dashboard)
```python
q = request.GET.get('q', '')
products_qs = Product.objects.filter(vendedor=request.user)
if q:
    products_qs = products_qs.filter(nombre__icontains=q)
paginator = Paginator(products_qs.order_by('-fecha_creacion'), 10)
page_obj = paginator.get_page(request.GET.get('page', 1))
```

---

## Dependencias Críticas

| Librería | Uso | Riesgo |
|----------|-----|--------|
| `mercadopago` | SDK para Mercado Pago (preference, payment fetch) | Sin ella, no importa correctamente en tiempo de ejecución |
| `django-allauth` | Social login + Sites framework | Requiere `AccountMiddleware` en settings |
| `Pillow` | Procesamiento de ImageField | Necesaria si subes fotos/banners |
| `channels` | Websockets (configurado pero no en uso activo) | En memoria; reemplazar con Redis en prod |

---

## Variables de Entorno Críticas (`.env`)

```
MERCADO_PAGO_ACCESS_TOKEN=APP_USR_...
MERCADO_PAGO_PUBLIC_KEY=APP_USR_...
SOCIAL_AUTH_GOOGLE_CLIENT_ID=...
SOCIAL_AUTH_GOOGLE_SECRET=...
SOCIAL_AUTH_GITHUB_KEY=...
SOCIAL_AUTH_GITHUB_SECRET=...
SECRET_KEY=...
DEBUG=True  # (False en prod)
ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_SITE_ID=1
```

---

## Archivos Clave para Cada Tarea

| Tarea | Archivo Primario | Secundarios |
|-------|------------------|-------------|
| Editar flujo usuarios | `users/views.py`, `users/forms.py` | `users/models.py`, templates `users/*.html` |
| Cambiar checkout | `products/views.py` (función `checkout`) | `products/models.py` (Order/OrderItem), settings (`MERCADO_PAGO_*`) |
| Debuggear OAuth | `social_views.py`, `settings.py` (Site.domain, INSTALLED_APPS) | `create_social_apps.py`, `templates/socialaccount/providers/*` |
| Agregar busca/filtro | `products/views.py` (home, seller_dashboard) | Template correspondiente + Paginator |
| Subir imágenes | `forms.py` (ImageField), `views.py` (request.FILES) | Template (enctype), `settings.py` (MEDIA_*) |

---

## Comandos Útiles

```powershell
# Crear/actualizar SocialApps desde .env
python create_social_apps.py

# Validar sistema completo (Site + SocialApps + endpoints HTTP)
python validate_social_login.py

# Crear datos de prueba
python create_test_data.py

# Listar/inspeccionar objetos en shell
python manage.py shell
>>> from click_compra.users.models import User
>>> User.objects.filter(role='seller').count()
```

---

## Notas de Seguridad & Deployment

- ❌ **NO** commitear `.env` — usar variables de entorno en CI/prod
- ✅ Webhook de Mercado Pago: verificar firma HMAC (opcional pero recomendado en prod)
- ✅ En prod: cambiar `DEBUG=False`, generar `SECRET_KEY` segura, usar PostgreSQL en lugar de SQLite
- ✅ Webhooks en prod: requieren URL pública HTTPS (ngrok solo para dev)
