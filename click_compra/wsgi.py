"""
WSGI config for click_compra project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')

application = get_wsgi_application()