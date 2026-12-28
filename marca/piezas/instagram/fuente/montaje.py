"""rejilla.png (perfil: 3 columnas, lo último arriba a la izquierda, recorte 3:4) y hoja.png."""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
BASE = os.path.dirname(os.path.abspath(__file__)) + '/..'
todos = sorted(f for f in glob.glob(BASE + '/20*.png'))
feed = [f for f in todos if 'historia' not in f and ('presentacion' not in f or f.endswith('-1.png'))]
W, H, S = 360, 480, 4
g = Image.new('RGB', (3 * W + 2 * S, ((len(feed) + 2) // 3) * (H + S) - S), 'white')
for i, f in enumerate(reversed(feed)):
    im = Image.open(f).convert('RGB').crop((34, 0, 1046, 1350)).resize((W, H), Image.LANCZOS)
    g.paste(im, ((i % 3) * (W + S), (i // 3) * (H + S)))
g.save(BASE + '/rejilla.png')
w, cols = 360, 5
filas = (len(todos) + cols - 1) // cols
hoja = Image.new('RGB', (cols * (w + 24) + 24, filas * (450 + 50) + 24), (235, 232, 228))
d = ImageDraw.Draw(hoja)
for i, f in enumerate(todos):
    im = Image.open(f).convert('RGB'); im.thumbnail((w, 450), Image.LANCZOS)
    x, y = 24 + (i % cols) * (w + 24), 24 + (i // cols) * 500
    hoja.paste(im, (x + (w - im.width) // 2, y))
    d.text((x, y + 458), os.path.basename(f)[:-4], fill=(74, 14, 24), font=ImageFont.load_default(18))
hoja.save(BASE + '/hoja.png')
