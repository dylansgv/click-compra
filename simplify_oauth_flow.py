#!/usr/bin/env python
"""Actualizar los botones de login para ir directo a allauth sin páginas intermedias"""

file_path = r'c:\Users\User\Desktop\Click&Compra\templates\users\login.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Cambiar los href para ir directo a allauth con process=login
content = content.replace(
    '<a href="/social/google/start/" class="btn btn-danger">Iniciar sesión con Google</a>',
    '<a href="/accounts/google/login/?process=login" class="btn btn-danger">Iniciar sesión con Google</a>'
)

content = content.replace(
    '<a href="/social/github/start/" class="btn btn-dark">Iniciar sesión con GitHub</a>',
    '<a href="/accounts/github/login/?process=login" class="btn btn-dark">Iniciar sesión con GitHub</a>'
)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Botones actualizados para ir directo a Google/GitHub sin páginas blancas")
print("   - Google: /accounts/google/login/?process=login")
print("   - GitHub: /accounts/github/login/?process=login")
