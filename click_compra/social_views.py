"""
Vistas personalizadas para el login social con Google y GitHub
Estas vistas muestran una página intermedia (información) y luego el botón en el template
inicia la redirección real a los proveedores.
"""
from django.shortcuts import redirect
from django.http import HttpResponse
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.github.views import GitHubOAuth2Adapter
from allauth.socialaccount.models import SocialApp
import logging


logger = logging.getLogger('click_compra.social_views')


# Vista para Google
def google_start(request):
    if request.user.is_authenticated:
        return HttpResponse('Ya estás autenticado.')
    logger.info('Iniciando flujo OAuth con Google')
    # Redirigir directamente al flujo OAuth de allauth
    return redirect('/accounts/google/login/')


# Vista para GitHub
def github_start(request):
    if request.user.is_authenticated:
        return HttpResponse('Ya estás autenticado.')
    logger.info('Iniciando flujo OAuth con GitHub')
    # Redirigir directamente al flujo OAuth de allauth
    return redirect('/accounts/github/login/')
