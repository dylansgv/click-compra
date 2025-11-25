#!/usr/bin/env python
import re

file_path = r'c:\Users\User\Desktop\Click&Compra\templates\users\login.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Usar regex para ser más seguro y flexible
content = re.sub(
    r'<a href="/social/google/"\s+class="btn btn-danger">Iniciar sesión con Google</a>',
    '<a href="/social/google/start/" class="btn btn-danger">Iniciar sesión con Google</a>',
    content
)

content = re.sub(
    r'<a href="/social/github/"\s+class="btn btn-dark">Iniciar sesión con GitHub</a>',
    '<a href="/social/github/start/" class="btn btn-dark">Iniciar sesión con GitHub</a>',
    content
)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Botones actualizados a /social/google/start/ y /social/github/start/")

# Verificar
with open(file_path, 'r', encoding='utf-8') as f:
    updated = f.read()
    if '/social/google/start/' in updated and '/social/github/start/' in updated:
        print("✅ Verificación exitosa: los URLs fueron actualizados correctamente")
    else:
        print("❌ Error: los URLs no se actualizaron correctamente")
