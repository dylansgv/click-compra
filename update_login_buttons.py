#!/usr/bin/env python
# Script para actualizar los href de los botones de login social
import os

file_path = os.path.join(os.path.dirname(__file__), 'templates', 'users', 'login.html')

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Actualizar los href para que vayan a /start/
content = content.replace(
    '<a href="/social/google/" class="btn btn-danger">Iniciar sesión con Google</a>',
    '<a href="/social/google/start/" class="btn btn-danger">Iniciar sesión con Google</a>'
)

content = content.replace(
    '<a href="/social/github/" class="btn btn-dark">Iniciar sesión con GitHub</a>',
    '<a href="/social/github/start/" class="btn btn-dark">Iniciar sesión con GitHub</a>'
)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Archivo login.html actualizado: botones ahora van a /social/google/start/ y /social/github/start/")
