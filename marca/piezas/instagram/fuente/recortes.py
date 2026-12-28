"""Recorta las fotos de producto a su caja alfa y limpia halos, sin tocar el producto."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import os
BASE = os.path.dirname(os.path.abspath(__file__))
P = BASE + '/../../../assets/Productos/'
for src, nombre in [('galleta-foto.webp','choco'), ('galleta-lotus.webp','lotus'), ('galleta-pistacho.webp','pistacho'),
                    ('vaso-foto.png','vaso'), ('bebida-lata.webp','lata'), ('snack-bolsa.png','bolsa'), ('chocolatina.png','chocolatina')]:
    im = Image.open(P + src).convert('RGBA')
    r, g, b, a = im.split()
    if nombre == 'pistacho':
        # el halo es negro puro semitransparente; la galleta nunca lo es
        luz = ImageChops.lighter(ImageChops.lighter(r, g), b)
        halo = ImageChops.multiply(luz.point(lambda v: 255 if v <= 14 else 0), a.point(lambda v: 255 if v < 250 else 0))
        limpio = ImageChops.subtract(a, halo)
        # borde: quita 1 px del filo oscurecido por el halo
        a = ImageChops.darker(limpio, limpio.filter(ImageFilter.MinFilter(3)))
    a = a.point(lambda v: 0 if v < 40 else v)
    if nombre == 'vaso':
        # solo el vaso: fuera las motas sueltas del recorte, que falsean la línea de apoyo
        m = a.point(lambda v: 255 if v >= 128 else 0)
        ImageDraw.floodfill(m, (im.width // 2, im.height // 2), 128)
        vaso = m.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(3))
        a = ImageChops.darker(a, vaso)
    im.putalpha(a)
    final = im.crop(a.getbbox())
    final.thumbnail((1440, 1440), Image.LANCZOS)  # ninguna pieza lo usa más ancho
    final.save(f'{BASE}/recortes/{nombre}.png', optimize=True)
