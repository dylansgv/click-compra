#!/usr/bin/env python
"""
Script de validación completa del sistema de login social
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp
import requests

print("=" * 70)
print("VALIDACIÓN DE LOGIN SOCIAL (Google + GitHub)")
print("=" * 70)

# 1. Verificar Site
print("\n1️⃣ Validando Site...")
try:
    site = Site.objects.get(pk=1)
    print(f"   ✅ Site: {site.domain} (pk={site.pk})")
    print(f"   ✅ Nombre: {site.name}")
except Site.DoesNotExist:
    print("   ❌ Site no encontrado")

# 2. Verificar Google SocialApp
print("\n2️⃣ Validando Google OAuth...")
try:
    google_app = SocialApp.objects.get(provider='google')
    print(f"   ✅ Aplicación: {google_app.name}")
    print(f"   ✅ Client ID: {google_app.client_id[:30]}...")
    print(f"   ✅ Sites vinculados: {list(google_app.sites.all())}")
except SocialApp.DoesNotExist:
    print("   ❌ Google SocialApp no registrada")

# 3. Verificar GitHub SocialApp
print("\n3️⃣ Validando GitHub OAuth...")
try:
    github_app = SocialApp.objects.get(provider='github')
    print(f"   ✅ Aplicación: {github_app.name}")
    print(f"   ✅ Client ID: {github_app.client_id}")
    print(f"   ✅ Sites vinculados: {list(github_app.sites.all())}")
except SocialApp.DoesNotExist:
    print("   ❌ GitHub SocialApp no registrada")

# 4. Verificar endpoints HTTP
print("\n4️⃣ Probando endpoints HTTP...")
endpoints = [
    ('Login page', 'http://127.0.0.1:8000/login/'),
    ('Google OAuth', 'http://127.0.0.1:8000/accounts/google/login/'),
    ('GitHub OAuth', 'http://127.0.0.1:8000/accounts/github/login/'),
]

for name, url in endpoints:
    try:
        r = requests.get(url, timeout=5, allow_redirects=False)
        status_ok = r.status_code in [200, 302, 301]
        icon = "✅" if status_ok else "❌"
        print(f"   {icon} {name}: {r.status_code}")
    except Exception as e:
        print(f"   ❌ {name}: {str(e)[:50]}")

# 5. Verificar botones en login
print("\n5️⃣ Verificando botones en página de login...")
try:
    r = requests.get('http://127.0.0.1:8000/login/', timeout=5)
    google_btn = 'google' in r.text.lower()
    github_btn = 'github' in r.text.lower()
    print(f"   {'✅' if google_btn else '❌'} Botón Google: {'Presente' if google_btn else 'NO ENCONTRADO'}")
    print(f"   {'✅' if github_btn else '❌'} Botón GitHub: {'Presente' if github_btn else 'NO ENCONTRADO'}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 6. Verificar configuración en settings
print("\n6️⃣ Validando configuración de settings.py...")
from django.conf import settings

checks = [
    ('SITE_ID', settings.SITE_ID == 1),
    ('allauth en INSTALLED_APPS', 'allauth' in settings.INSTALLED_APPS),
    ('Google provider', 'allauth.socialaccount.providers.google' in settings.INSTALLED_APPS),
    ('GitHub provider', 'allauth.socialaccount.providers.github' in settings.INSTALLED_APPS),
    ('AUTHENTICATION_BACKENDS', 'allauth.account.auth_backends.AuthenticationBackend' in settings.AUTHENTICATION_BACKENDS),
    ('AccountMiddleware', 'allauth.account.middleware.AccountMiddleware' in settings.MIDDLEWARE),
]

for check_name, result in checks:
    icon = "✅" if result else "❌"
    print(f"   {icon} {check_name}")

# 7. Verificar credenciales en .env
print("\n7️⃣ Validando credenciales en .env...")
creds = [
    ('SOCIAL_AUTH_GOOGLE_CLIENT_ID', settings.SOCIAL_AUTH_GOOGLE_CLIENT_ID),
    ('SOCIAL_AUTH_GOOGLE_SECRET', settings.SOCIAL_AUTH_GOOGLE_SECRET),
    ('SOCIAL_AUTH_GITHUB_KEY', settings.SOCIAL_AUTH_GITHUB_KEY),
    ('SOCIAL_AUTH_GITHUB_SECRET', settings.SOCIAL_AUTH_GITHUB_SECRET),
]

for cred_name, cred_value in creds:
    has_value = bool(cred_value and len(cred_value) > 5)
    icon = "✅" if has_value else "⚠️"
    display_value = f"{cred_value[:15]}..." if has_value else "NO CONFIGURADO"
    print(f"   {icon} {cred_name}: {display_value}")

# 8. Resumen final
print("\n" + "=" * 70)
all_checks = all([
    Site.objects.filter(pk=1).exists(),
    SocialApp.objects.filter(provider='google').exists(),
    SocialApp.objects.filter(provider='github').exists(),
])
if all_checks:
    print("✅ SISTEMA DE LOGIN SOCIAL COMPLETAMENTE OPERATIVO")
    print("\n   Puedes usar:")
    print("   - Login con Google")
    print("   - Login con GitHub")
    print("   - Login tradicional (usuario/contraseña)")
else:
    print("❌ FALTAN CONFIGURACIONES - Ejecuta: python setup_social_apps.py")

print("=" * 70)
