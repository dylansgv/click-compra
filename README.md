# Click&Compra — Plataforma de Compra y Venta

Una plataforma de e-commerce construida con **Django**, integrada con **Mercado Pago** para pagos seguros. Permite que compradores y vendedores interactúen en un marketplace donde los vendedores pueden gestionar productos y los compradores pueden comprar de forma segura.

## 🚀 Quick Start (Desarrollo Local)

### Requisitos Previos
- Python 3.11+ (recomendado 3.13)
- pip y virtualenv
- Git

### Instalación

1. **Clonar el repositorio**
   ```bash
   git clone <repo-url>
   cd Click&Compra
   ```

2. **Crear y activar el entorno virtual**
   ```powershell
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   
   # macOS/Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   # Copiar plantilla y editar con tus credenciales (especialmente Mercado Pago)
   cp .env.example .env
   # Edita .env con tu editor favorito y cambia:
   # - MERCADO_PAGO_ACCESS_TOKEN
   # - MERCADO_PAGO_PUBLIC_KEY
   # - SECRET_KEY (para producción, generar una segura)
   ```

5. **Ejecutar migraciones y pruebas**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py check
   ```

6. **Crear un superusuario (admin)**
   ```bash
   python manage.py createsuperuser
   # Ingresa email y contraseña cuando se te pida
   ```

7. **Iniciar el servidor**
   ```bash
   python manage.py runserver
   ```
   Accede a: **http://127.0.0.1:8000/**

---

## 🏗️ Arquitectura y Flujo Principal

### Estructura del Proyecto
```
click_compra/
├── users/              # Gestión de usuarios (buyers/sellers)
│   ├── models.py       # User, SellerProfile
│   ├── views.py        # register, login, profile edit
│   └── forms.py        # BuyerRegistrationForm, SellerRegistrationForm
├── products/           # Productos, carrito, checkout
│   ├── models.py       # Product, Cart, CartItem, Order, OrderItem
│   ├── views.py        # home, product_detail, checkout, cart, webhook
│   └── forms.py        # ProductForm, MessageForm
├── templates/          # Templates HTML (Bootstrap 5)
│   ├── base.html       # Navegación y layout base
│   ├── users/          # Plantillas de usuarios
│   └── products/       # Plantillas de productos
├── static/             # CSS, JS, imágenes
│   ├── css/styles.css
│   └── img/            # Logos, SVG, favicon
└── settings.py         # Configuración Django
```

### Flujo de Compra (Buyer)
1. **Registro y Login**: Comprador se registra y recibe perfil con foto opcional.
2. **Exploración**: Navega productos filtrados por categoría o búsqueda.
3. **Carrito**: Agrega productos al carrito (gestión en session/DB).
4. **Checkout**:
   - Valida el carrito.
   - Crea una `Order` en la BD.
   - Inicializa SDK de Mercado Pago.
   - Crea una `preference` con items, URLs de callback y webhook.
   - Redirige al `init_point` (interfaz de pago de Mercado Pago).
5. **Pago**:
   - Usuario completa el pago en Mercado Pago.
   - Mercado Pago envía notificación al webhook → actualiza `Order.status`.
   - Usuario es redirigido a `order_success`, `order_failure` o `order_pending`.
6. **Confirmación**: Vendedor recibe notificación de nueva orden (futura integración).

### Flujo de Vendedor
1. **Registro**: Se registra como vendedor y completa su perfil (foto, redes sociales, datos bancarios).
2. **Panel de Vendedor**: Dashboard con listado de sus productos (buscar, paginar).
3. **Agregar Producto**: Sube foto, nombre, descripción, precio, stock.
4. **Editar/Eliminar**: Desde el dashboard puede editar nombre, precio, foto, o eliminar productos.
5. **Contacto**: Compradores pueden contactar al vendedor via mensajes directos.

---

## 🔌 Integraciones Clave

### Mercado Pago
**Setup**:
- Crear cuenta en [mercadopago.com.ar](https://www.mercadopago.com.ar)
- Obtener `Access Token` y `Public Key` desde la cuenta
- Copiar a `.env` o `settings.py`

**Flujo**:
- `checkout` view crea una `preference` con:
  - Items del carrito
  - URLs de callback (`back_urls`)
  - URL del webhook (`notification_url`)
  - `external_reference` = `Order.id` para mapeo

**Webhook**:
- Endpoint: `POST /webhook/mercado-pago/`
- Recibe notificaciones de pagos
- Actualiza `Order.status` según resultado (`approved`, `cancelled`, `pending`)
- Para pruebas locales: usar **ngrok** para exponer URL local
  ```bash
  ngrok http 8000
  # Copiar URL generada a Mercado Pago dashboard (settings → webhooks)
  ```

---

## 🧪 Testing

### Ejecutar Todos los Tests
```bash
python manage.py test click_compra -v 2
```

### Tests Específicos
```bash
# Tests de edición/eliminación de productos
python manage.py test click_compra.products.test_products -v 2

# Tests de checkout (cuando se añadan)
python manage.py test click_compra.products.ProductCheckoutTests -v 2
```

### Cobertura
```bash
pip install coverage
coverage run --source='click_compra' manage.py test click_compra
coverage report
coverage html  # Genera reporte HTML en htmlcov/
```

---

## 📋 Rol: Comprador

- Registrarse con email y contraseña
- Opción de subir foto de perfil
- Buscar y filtrar productos
- Agregar a carrito
- Checkout seguro con Mercado Pago
- Ver historial de órdenes
- Contactar vendedores

## 📋 Rol: Vendedor

- Registrarse con datos empresariales
- Completar perfil: foto, descripción, redes sociales (Instagram, Facebook, Twitter, TikTok)
- Agregar productos (foto, nombre, descripción, precio, stock)
- Editar/eliminar productos desde dashboard
- Buscar y paginar sus productos
- Recibir mensajes de compradores
- Ver órdenes recibidas

---

## 🎨 Diseño y Frontend

**Framework**: Bootstrap 5 + Bootstrap Icons
**Paleta de Colores**:
- Marrón cálido: `#594A3C` (header, títulos)
- Blanco crema: `#FFECEB` (fondo, paneles)
- Rojo coral: `#FF6B6B` (CTA, botones)
- Gris neutral: `#8B7355` (textos)

**Componentes**:
- Navbar con logo SVG
- Tarjetas de productos con imagen y detalles
- Paneles con sombra sutiles
- Formularios Bootstrap con validación
- Paginación integrada en dashboards

---

## 📦 Assets y Media

**Logos**:
- `static/img/logo.svg` — Logo principal
- `static/img/logo-mark.svg` — Icono/marca
- `static/img/favicon.svg` — Favicon

**Favicons Generados** (opcional, local):
```bash
pip install cairosvg
python tools/generate_favicons.py
# Genera favicon-16.png, favicon-32.png, favicon.ico
```

**Imágenes de Usuarios**:
- `users/profiles/` — Fotos de perfil de compradores y vendedores
- `products/` — Fotos de productos

---

## 🔒 Seguridad y Configuración

### Producción Checklist
- [ ] Cambiar `DEBUG = False` en `settings.py`
- [ ] Generar `SECRET_KEY` nueva y segura
- [ ] Configurar `ALLOWED_HOSTS` con tu dominio
- [ ] Usar base de datos robusta (PostgreSQL)
- [ ] Configurar HTTPS/SSL
- [ ] Verificar firma de webhooks de Mercado Pago
- [ ] Usar gestor de variables de entorno (ej.: python-dotenv)
- [ ] Configurar email para notificaciones

### Variables de Entorno Críticas
- `MERCADO_PAGO_ACCESS_TOKEN` — Token de acceso (proteger bien)
- `SECRET_KEY` — Clave secreta Django (generar segura)
- `DEBUG` — Siempre `False` en producción
- `ALLOWED_HOSTS` — Dominios permitidos

---

## 🚀 Deployment

### Opción 1: Heroku
```bash
pip install gunicorn
pip freeze > requirements.txt
# Crear Procfile, .gitignore, etc.
# Configurar variables en Heroku
git push heroku main
```

### Opción 2: DigitalOcean / AWS / GCP
- Usar `gunicorn` o `daphne` (para Channels)
- Nginx como reverse proxy
- PostgreSQL en nube
- Collectstatic + CDN para assets

---

## 📚 Referencia Rápida para Agentes IA

Ver **`.github/copilot-instructions.md`** para instrucciones detalladas dirigidas a agentes de IA:
- Quick start dev
- Arquitectura y flujo principal
- Integraciones externas
- Convenciones y patrones
- Media y assets
- Debugging y pruebas
- Ejemplos de ediciones comunes

---

## 🤝 Contribuir

1. Fork el repo
2. Crear rama: `git checkout -b feature/nombre-feature`
3. Commit: `git commit -m "Add feature"`
4. Push: `git push origin feature/nombre-feature`
5. PR a `develop` o `main`

---

## 📝 Licencia

Este proyecto es privado. Contacta al equipo para permisos.

---

## 💬 Soporte

Para dudas o bugs, abre un issue en GitHub o contacta al equipo.

---

**Última actualización**: Noviembre 10, 2025
