"""
Utility script to generate PNG favicons and a .ico file from the SVG logo.
Requires: cairosvg and pillow

Usage (from project root):
    pip install cairosvg pillow
    python tools/generate_favicons.py

This will read `static/img/logo-mark.svg` and `static/img/favicon.svg` and produce:
  - static/img/favicon-16.png
  - static/img/favicon-32.png
  - static/img/favicon.ico

The script is intentionally small and defensive (checks files exist).
"""
import os
from pathlib import Path

try:
    import cairosvg
    from PIL import Image
except Exception:
    print('Este script requiere `cairosvg` y `Pillow`. Instalalos con: pip install cairosvg pillow')
    raise

ROOT = Path(__file__).resolve().parents[1]
SVG = ROOT / 'static' / 'img' / 'favicon.svg'
OUT_DIR = ROOT / 'static' / 'img'

if not SVG.exists():
    print(f'No se encontró {SVG}. Asegúrate de que exista el favicon.svg (o logo-mark.svg) en static/img/')
    raise SystemExit(1)

OUT_DIR.mkdir(parents=True, exist_ok=True)

print('Generando PNG 32x32...')
cairosvg.svg2png(url=str(SVG), write_to=str(OUT_DIR / 'favicon-32.png'), output_width=32, output_height=32)
print('Generando PNG 16x16...')
cairosvg.svg2png(url=str(SVG), write_to=str(OUT_DIR / 'favicon-16.png'), output_width=16, output_height=16)

# Crear .ico con Pillow: combo de 16x16 y 32x32
img32 = Image.open(str(OUT_DIR / 'favicon-32.png'))
img16 = Image.open(str(OUT_DIR / 'favicon-16.png'))

ico_path = OUT_DIR / 'favicon.ico'
img32.save(str(ico_path), format='ICO', sizes=[(32,32),(16,16)])

print('Favicons generados:')
print(' -', OUT_DIR / 'favicon-16.png')
print(' -', OUT_DIR / 'favicon-32.png')
print(' -', ico_path)
print('\nEn tu plantilla `templates/base.html` ya hay referencias al SVG; después de generar estos archivos puedes añadir enlaces opcionales:' )
print("<link rel=\"icon\" type=\"image/png\" href=\"{% static 'img/favicon-32.png' %}\">")
print("<link rel=\"shortcut icon\" href=\"{% static 'img/favicon.ico' %}\">")
