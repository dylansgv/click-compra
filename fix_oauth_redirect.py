#!/usr/bin/env python
"""Actualizar social_views.py para agregar el parámetro process=login"""

content = '''"""
Vistas personalizadas para el login social con Google y GitHub
Estas vistas redirigen directamente al flujo OAuth de allauth
"""
from django.shortcuts import redirect


def google_login_page(request):
    """
    Renderiza el template intermedio para Google (templates/socialaccount/providers/google/login.html).
    El template contiene el enlace que inicia OAuth (en los botones).
    """
    from django.shortcuts import render
    return render(request, 'socialaccount/providers/google/login.html')


def github_login_page(request):
    """
    Renderiza el template intermedio para GitHub (templates/socialaccount/providers/github/login.html).
    El template contiene el enlace que inicia OAuth (en los botones).
    """
    from django.shortcuts import render
    return render(request, 'socialaccount/providers/github/login.html')


def google_start(request):
    """Inicia el flujo OAuth con Google directamente (sin página de confirmación)"""
    return redirect('/accounts/google/login/?process=login')


def github_start(request):
    """Inicia el flujo OAuth con GitHub directamente (sin página de confirmación)"""
    return redirect('/accounts/github/login/?process=login')
'''

file_path = r'c:\Users\User\Desktop\Click&Compra\click_compra\social_views.py'
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ social_views.py actualizado con parámetro process=login")
