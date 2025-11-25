"""
Utility script to generate PNG favicons from an SVG/image using Pillow (sin necesidad de cairosvg).
Genera archivos PNG pequeños que sirven como favicons.

Usage (from project root):
    python tools/generate_favicons_simple.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / 'static' / 'img'

OUT_DIR.mkdir(parents=True, exist_ok=True)

# Crear favicon 32x32 simple (fondo azul navy con "C" blanca)
print('Generando favicon-32.png...')
img32 = Image.new('RGB', (32, 32), color='#2C5282')  # Azul navy
draw32 = ImageDraw.Draw(img32)
# Dibujar un cuadrado blanco simple (alternativa a texto que requeriría fuentes)
draw32.rectangle([8, 8, 24, 24], fill='white')
img32.save(str(OUT_DIR / 'favicon-32.png'))

# Crear favicon 16x16 simple
print('Generando favicon-16.png...')
img16 = Image.new('RGB', (16, 16), color='#2C5282')
draw16 = ImageDraw.Draw(img16)
draw16.rectangle([4, 4, 12, 12], fill='white')
img16.save(str(OUT_DIR / 'favicon-16.png'))

# Crear .ico a partir de la imagen 32x32
print('Generando favicon.ico...')
ico_path = OUT_DIR / 'favicon.ico'
img32.save(str(ico_path), format='ICO')

print('✅ Favicons generados:')
print(f' - {OUT_DIR / "favicon-16.png"} (16x16)')
print(f' - {OUT_DIR / "favicon-32.png"} (32x32)')
print(f' - {ico_path} (ico)')
print('\n💡 Nota: Se generaron favicons simples. Para favicons profesionales, considera:')
print('   - Usar un servicio online (favicon.io, realfavicongenerator.net)')
print('   - O instalar libcairo en Windows (requiere pasos adicionales)')
