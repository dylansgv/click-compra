#!/usr/bin/env python
import os

script_content = '''"""
Vistas personalizadas para el login social con Google y GitHub
Estas vistas redirigen directamente a los proveedores OAuth
"""
from django.shortcuts import redirect
from allauth.socialaccount.providers.google.views import oauth2_login as google_oauth2_login
from allauth.socialaccount.providers.github.views import oauth2_login as github_oauth2_login


def google_login_page(request):
    """
    Redirige directamente a Google OAuth
    """
    return google_oauth2_login(request)


def github_login_page(request):
    """
    Redirige directamente a GitHub OAuth
    """
    return github_oauth2_login(request)
'''

file_path = os.path.join(os.path.dirname(__file__), 'click_compra', 'social_views.py')
with open(file_path, 'w') as f:
    f.write(script_content)

print("✅ Archivo social_views.py actualizado correctamente")
