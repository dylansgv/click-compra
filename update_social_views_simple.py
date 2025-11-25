#!/usr/bin/env python
"""Script para actualizar social_views.py con redirecciones simples"""

content = '''"""
Vistas personalizadas para el login social con Google y GitHub
Estas vistas muestran una página intermedia (información) y luego el botón en el template
inicia la redirección real a los proveedores.
"""
from django.shortcuts import render, redirect


def google_login_page(request):
    """
    Renderiza el template intermedio para Google (templates/socialaccount/providers/google/login.html).
    El template contiene el enlace que inicia OAuth (en los botones).
    """
    return render(request, 'socialaccount/providers/google/login.html')


def github_login_page(request):
    """
    Renderiza el template intermedio para GitHub (templates/socialaccount/providers/github/login.html).
    El template contiene el enlace que inicia OAuth (en los botones).
    """
    return render(request, 'socialaccount/providers/github/login.html')


def google_start(request):
    """Inicia el flujo OAuth con Google redirigiendo a /accounts/google/login/"""
    return redirect('/accounts/google/login/')


def github_start(request):
    """Inicia el flujo OAuth con GitHub redirigiendo a /accounts/github/login/"""
    return redirect('/accounts/github/login/')
'''

file_path = r'c:\Users\User\Desktop\Click&Compra\click_compra\social_views.py'
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ social_views.py actualizado con redirecciones simples")
