"""Reduce los PNG finales a paleta de 256 colores (libimagequant, sin pérdida visible).
Necesita: pip install pillow imagequant. Uso, tras render.js y montaje.py: python3 optimizar.py"""
import glob, os
import imagequant
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
for f in glob.glob(BASE + '/../*.png') + glob.glob(BASE + '/recortes/*.png'):
    im = Image.open(f)
    if im.mode == 'P':
        continue
    q = imagequant.quantize_pil_image(im.convert('RGBA'), dithering_level=1.0, max_colors=256, min_quality=0, max_quality=100)
    tmp = f + '.tmp'
    q.save(tmp, 'PNG', optimize=True)
    if os.path.getsize(tmp) < os.path.getsize(f):
        os.replace(tmp, f)
    else:
        os.remove(tmp)
