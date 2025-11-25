#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'click_compra.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

# Crear usuario de prueba
user, created = User.objects.get_or_create(
    username='buyer_test',
    defaults={
        'email': 'buyer_test@example.com',
        'first_name': 'Test',
        'last_name': 'Buyer',
        'role': 'buyer'
    }
)
if created:
    user.set_password('TestPass123!')
    user.save()
    print(f"✅ Usuario creado: {user.username}")
else:
    print(f"✅ Usuario existe: {user.username}")
    # Update password just in case
    user.set_password('TestPass123!')
    user.save()
