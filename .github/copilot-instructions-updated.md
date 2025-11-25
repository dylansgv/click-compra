# Instrucciones breves para agentes AI — Click&Compra

Objetivo: dar al agente la información mínima y concreta para trabajar productivamente en este repo Django (dev local).

1) Quick start (Windows PowerShell)

- Instalar deps y paquetes opcionales:
```powershell
pip install -r requirements.txt; pip install mercadopago
# Opcional para favicons: pip install cairosvg pillow
```

- Migraciones y servidor:
```powershell
python manage.py makemigrations; python manage.py migrate; python manage.py check; python manage.py runserver 127.0.0.1:8000
```

2) Estructura y archivos clave (leer antes de editar)

- `click_compra/` — configuración global (`settings.py`, `urls.py`), incluye apps `products`, `users` y `social_views.py`.
- `click_compra/products/` — modelos `Order`, `OrderItem`, vistas del checkout y webhook (`checkout`, `mercado_pago_webhook`).
- `click_compra/users/` — registros, perfiles buyer/seller, forms y context processors.
- `templates/` — overrides de allauth y UI (ver `templates/socialaccount/providers/*` y `templates/users/login.html`).
- `create_social_apps.py` — script para crear/actualizar `Site` y `SocialApp` desde variables de entorno.

3) Integraciones y puntos de fallo comunes

- Mercado Pago: claves en `settings.py` (`MERCADO_PAGO_*`). Webhook requiere URL pública (usar ngrok). Ver `products/views.py`.
- Autenticación social (django-allauth): providers Google y GitHub están configurados. IMPORTANT: debes ajustar `Site.domain` y registrar las Redirect URIs en Google/GitHub para evitar `redirect_uri_mismatch`.
  - Env vars para SocialApp: `SOCIAL_AUTH_GOOGLE_CLIENT_ID`, `SOCIAL_AUTH_GOOGLE_SECRET`, `SOCIAL_AUTH_GITHUB_KEY`, `SOCIAL_AUTH_GITHUB_SECRET`.
  - Script útil: `create_social_apps.py` (ejecutar para añadir SocialApp al sitio).

4) Comandos y comprobaciones útiles (rápido)

- Ver / actualizar `Site` desde shell:
```powershell
python manage.py shell -c "from django.contrib.sites.models import Site; print(Site.objects.get(id=1).domain)"
python manage.py shell -c "s=Site.objects.get(id=1); s.domain='127.0.0.1:8000'; s.name=s.domain; s.save()"
```

- Ejecutar script que crea SocialApps (usa `.env`):
```powershell
python create_social_apps.py
```

- Probar inicio de OAuth sin seguir redirs (ver cabecera Location):
```powershell
# PowerShell: no seguir redirs con Invoke-WebRequest
Invoke-WebRequest -Uri "http://127.0.0.1:8000/accounts/google/login/?process=login" -MaximumRedirection 0 -UseBasicParsing -ErrorAction SilentlyContinue
```

5) Patrones y convenciones del repo

- Vistas: se prefieren function-based views (mirar `products/views.py` y `users/views.py`).
- Templates: se usan overrides de allauth en `templates/socialaccount/providers/` para personalizar botones y textos.
- Archivos estáticos en `static/`; `static/css/styles.css` controla paleta y espaciado.
- Media: `MEDIA_ROOT`/`MEDIA_URL` configurados en `settings.py`; los formularios que suben imágenes usan `enctype=\"multipart/form-data\"` y `request.FILES`.

6) Debugging rápido para issues sociales (ejemplo práctico)

- Síntoma: pantalla de Google con "redirect_uri_mismatch".
  - Causa típica: `Site.domain` difiere de la URI autorizada en Google Cloud. Solución: actualizar `Site.domain` (ver comandos arriba) y añadir la URI callback en Google Cloud Console:
    - `http://127.0.0.1:8000/accounts/google/login/callback/`
    - `http://localhost:8000/accounts/google/login/callback/`
  - Ver SocialApp en Django admin o con `create_social_apps.py`.

7) Tests y scripts existentes

- Hay scripts de validación y pruebas ad-hoc en el repo (`test_login_buttons.py`, `validate_oauth_flow.py`, `tools/`); ejecutar individualmente con `python <script>.py`.

8) Seguridad operativa

- Nunca comitear secretos. El repo usa `.env` (leer `settings.py`) — mantén client secrets fuera del VCS.

9) Archivos para revisar al comenzar una tarea

- `click_compra/settings.py` — variables sensibles y Sites/allauth config.
- `create_social_apps.py` — automatiza SocialApp + Site.
- `click_compra/social_views.py` y `templates/socialaccount/providers/*` — UX y redirecciones social.
- `click_compra/products/views.py` — checkout y webhook (MercadoPago).

Feedback: ¿quieres que reduzca esto a 10-12 líneas para pantallas pequeñas, o que incluya ejemplos de comando adicionales (ngrok, pytest)?
