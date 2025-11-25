#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp
from django.conf import settings

# Ensure Site exists
site_obj, created = Site.objects.get_or_create(id=settings.SITE_ID)
if created:
    site_obj.domain = os.getenv('SITE_URL', 'localhost:8000').replace('http://','').replace('https://','')
    site_obj.name = os.getenv('SITE_NAME', 'Click&Compra')
    site_obj.save()
    print('✅ Site created/updated:', site_obj.domain)
else:
    # update domain if placeholder
    site_obj.domain = os.getenv('SITE_URL', 'localhost:8000').replace('http://','').replace('https://','')
    site_obj.name = os.getenv('SITE_NAME', 'Click&Compra')
    site_obj.save()
    print('✅ Site ensured:', site_obj.domain)

# Create SocialApp entries if env vars present
# Google
google_client = os.getenv('SOCIAL_AUTH_GOOGLE_CLIENT_ID')
google_secret = os.getenv('SOCIAL_AUTH_GOOGLE_SECRET')
if google_client and google_secret:
    app, created = SocialApp.objects.get_or_create(provider='google', name='Google')
    app.client_id = google_client
    app.secret = google_secret
    app.save()
    if site_obj not in app.sites.all():
        app.sites.add(site_obj)
    print('✅ SocialApp Google configured')
else:
    print('ℹ️ Google SocialApp not configured (set SOCIAL_AUTH_GOOGLE_CLIENT_ID/SECRET in .env)')

# GitHub
github_key = os.getenv('SOCIAL_AUTH_GITHUB_KEY')
github_secret = os.getenv('SOCIAL_AUTH_GITHUB_SECRET')
if github_key and github_secret:
    app, created = SocialApp.objects.get_or_create(provider='github', name='GitHub')
    app.client_id = github_key
    app.secret = github_secret
    app.save()
    if site_obj not in app.sites.all():
        app.sites.add(site_obj)
    print('✅ SocialApp GitHub configured')
else:
    print('ℹ️ GitHub SocialApp not configured (set SOCIAL_AUTH_GITHUB_KEY/SECRET in .env)')
