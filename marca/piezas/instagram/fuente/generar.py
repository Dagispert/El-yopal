"""Genera los HTML fuente de las publicaciones. Uso: python3 generar.py && node render.js"""
import os, math
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
C = dict(granate='#8C1D2F', hondo='#4A0E18', crema='#FFF4E2', sol='#FFC83D', azul='#6F8FCF')
A = '../../../assets/'
ASPECTO = {n: Image.open(f'{BASE}/recortes/{n}.png').size for n in
           ['choco', 'lotus', 'pistacho', 'vaso', 'lata', 'bolsa', 'chocolatina']}

CSS = """
*{box-sizing:border-box}html,body{margin:0;padding:0}
body{width:1080px;overflow:hidden;font-family:'Figtree'}
.pieza{position:relative;width:1080px;height:1350px;overflow:hidden}
.pieza>*{position:absolute;margin:0;display:block}
.d{font-family:'Sansita';font-weight:900;line-height:.93;white-space:nowrap}
.r{font-family:'Figtree';font-weight:800;letter-spacing:.08em;text-transform:uppercase;line-height:1.2;white-space:nowrap}
.t{font-family:'Figtree';font-weight:600;line-height:1.3;white-space:nowrap}
.m{font-family:'Caveat Brush';line-height:1;white-space:nowrap}
"""

def pos(x=None, y=None, w=None, h=None, r=None, b=None, extra=''):
    s = ''.join(f'{k}:{v}px;' for k, v in (('left', x), ('top', y), ('width', w), ('height', h), ('right', r), ('bottom', b)) if v is not None)
    return s + extra

def txt(cls, s, size, color, x=None, y=None, w=None, r=None, b=None, extra=''):
    return f'<div class="{cls} txt" style="{pos(x, y, w, r=r, b=b)}font-size:{size}px;color:{C[color]};{extra}">{s}</div>'

def caja(x, y, w, h, color, radio=0, extra=''):
    return f'<div style="{pos(x, y, w, h)}background:{C[color]};border-radius:{radio}px;{extra}"></div>'

def prod(n, x, y, w, giro=0, sombra=None):
    """Producto recortado. sombra='dura' añade sombra de pegatina (vista cenital)."""
    s = f'transform:rotate({giro}deg);' if giro else ''
    if sombra:
        s += f'filter:drop-shadow({sombra}px {sombra}px 0 rgba(74,14,24,.30));'
    return f'<img class="ph" data-n="{n}" src="recortes/{n}.png" style="{pos(x, y, w)}{s}">'

def alto(n, w):
    return w * ASPECTO[n][1] / ASPECTO[n][0]

def pie_en(n, x, suelo, w, giro=0):
    """Producto de pie: su base toca la línea de suelo."""
    return prod(n, x, round(suelo - alto(n, w)), w, giro)

def suelo(x, w, y, color='hondo', op=.28, h=34):
    """Sombra plana de contacto."""
    return f'<div style="{pos(x, y - h/2, w, h)}border-radius:50%;background:{C[color]};opacity:{op}"></div>'

def logo(tinta, x=None, y=None, w=230, r=None, b=None):
    return f'<img class="logo" src="{A}Logos/logotipo-{tinta}.svg" style="{pos(x, y, w, r=r, b=b)}">'

def solete(cara, x, y, w):
    return f'<img class="sol" src="{A}Mascota/solete-{cara}.svg" style="{pos(x, y, w)}">'

def foto(ruta, x, y, w, h, iw, ix, iy, radio=40):
    """Foto en marco: iw = ancho al que se escala; (ix, iy) = desplazamiento dentro del marco."""
    return (f'<div class="marco" style="{pos(x, y, w, h)}overflow:hidden;border-radius:{radio}px">'
            f'<img src="{ruta}" style="position:absolute;left:{ix}px;top:{iy}px;width:{iw}px"></div>')

def pegatina(precio, x, y, d, sub='', giro=-8, borde='#FFFFFF'):
    s = f'<small style="display:block;font:800 {d*.095:.0f}px Figtree;letter-spacing:.08em;text-transform:uppercase">{sub}</small>' if sub else ''
    return (f'<div class="txt precio" style="{pos(x, y, d, d)}border-radius:50%;background:{C["sol"]};border:7px solid {borde};'
            f'box-shadow:4px 6px 0 {C["hondo"]};transform:rotate({giro}deg);display:flex;flex-direction:column;align-items:center;justify-content:center;color:{C["hondo"]}">'
            f'<b style="font:900 {d*.27:.0f}px Sansita;white-space:nowrap">{precio}</b>{s}</div>')

def tag(s, x, y, fondo, color, size=32, giro=-3):
    return (f'<div class="r txt" style="{pos(x, y)}font-size:{size}px;background:{C[fondo]};color:{C[color]};border:3px solid {C["hondo"]};'
            f'border-radius:99px;padding:14px 30px;transform:rotate({giro}deg)">{s}</div>')

def svg(cuerpo, w=1080, h=1350):
    return (f'<svg style="left:0;top:0;pointer-events:none" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round">{cuerpo}</svg>')

def trazo(d, color, grosor=14):
    return f'<path d="{d}" stroke="{C[color]}" stroke-width="{grosor}"/>'

def pincel(n, color):
    """Trazo continuo de la presentación: un solo recorrido de 5 láminas, cortado por lámina."""
    pts = []
    for x in range((n - 1) * 1080 - 40, n * 1080 + 41, 10):
        y = 1236 + 17 * math.sin(2 * math.pi * x / 1080 * 1.5) + 6 * math.sin(2 * math.pi * x / 1080 * .5)
        pts.append(f'{x - (n - 1) * 1080},{y:.1f}')
    x0 = 'M' + ' L'.join(pts)
    if n == 1:   # arranca dentro de la primera lámina
        x0 = 'M' + ' L'.join(p for p in pts if float(p.split(',')[0]) >= 96)
    if n == 5:   # y termina dentro de la última
        x0 = 'M' + ' L'.join(p for p in pts if float(p.split(',')[0]) <= 984)
    return svg(trazo(x0, color, 15))

PIEZAS = {}
def pieza(nombre, fondo, *partes, alto_px=1350):
    PIEZAS[nombre] = (alto_px, C[fondo], ''.join(partes))

def aviso(color, varias=False, y=1276, centro=False):
    """Aviso legal de imagen: siempre al margen izquierdo, al pie y por debajo del resto."""
    s = ('Imágenes ilustrativas. No son fotos reales del producto.' if varias
         else 'Imagen ilustrativa. No es una foto real del producto.')
    return f'<div class="t txt aviso" style="{pos(0, y, 1080) if centro else pos(96, y)}{'text-align:center;' if centro else ''}font-size:24px;font-weight:500;line-height:1.2;color:{C[color]}">{s}</div>'

def franja(color):
    """Franja fina para que el aviso no caiga sobre la foto."""
    return caja(0, 1258, 1080, 92, color)

# ───────────── A) Presentación (carrusel) ─────────────
pieza('2026-12-29-presentacion-1', 'granate',
    txt('r', 'Kiosco de barrio', 34, 'sol', 96, 120),
    txt('d', 'Hola, somos', 148, 'crema', 96, 250),
    logo('crema', 96, 512, 888),
    txt('t', 'Café recién hecho, galletas artesanas,<br>snacks, bebidas y revistas.', 42, 'crema', 96, 1074),
    pincel(1, 'sol'))

pieza('2026-12-29-presentacion-2', 'crema',
    foto(A + 'Fotos/kiosco-fachada.jpg', 48, 48, 984, 790, 1300, -190, -108),
    txt('r', 'Bajo el toldo granate', 34, 'granate', 96, 878),
    txt('d', 'Tu parada<br>de cada día', 124, 'granate', 96, 938),
    pincel(2, 'granate'))

pieza('2026-12-29-presentacion-3', 'sol',
    txt('d', 'Galletas<br>artesanas', 180, 'granate', 96, 100),
    prod('pistacho', 582, 466, 420, 8, 12),
    prod('lotus', 56, 494, 400, -10, 12),
    prod('choco', 252, 556, 562, 0, 14),
    txt('r', 'Choco chips · Lotus · Pistacho', 30, 'hondo', 96, 1150),
    pincel(3, 'granate'),
    aviso('hondo', True))

pieza('2026-12-29-presentacion-4', 'azul',
    txt('d', 'Café para<br>llevar', 182, 'hondo', 96, 128),
    caja(0, 1110, 1080, 240, 'crema'),
    suelo(311, 458, 1128, op=.3, h=42),
    pie_en('vaso', 320, 1134, 440),
    txt('r', 'Recién hecho', 34, 'granate', 96, 1156),
    pincel(4, 'granate'),
    aviso('granate'))

def circulo_mas(x, y, color):
    return txt('d', '+', 70, color, x, y)

pieza('2026-12-29-presentacion-5', 'granate',
    txt('d', 'Combínalos<br>como quieras', 122, 'crema', 96, 96),
    caja(96, 358, 888, 480, 'sol', 40),
    txt('d', '3 por 3,45 €', 112, 'granate', 140, 384),
    suelo(217, 110, 752, h=24), suelo(343, 180, 752, h=24), suelo(547, 310, 752, h=24),
    pie_en('lata', 229, 754, 86), pie_en('bolsa', 355, 754, 156), pie_en('chocolatina', 556, 752, 292),
    txt('r', 'bebida + snack + dulce', 34, 'hondo', 0, 778, w=1080, extra='text-align:center;'),
    caja(96, 860, 888, 270, 'crema', 40),
    txt('r', 'Café + galleta', 34, 'granate', 140, 894),
    txt('t', 'por solo', 40, 'hondo', 140, 944),
    txt('d', '5 €', 122, 'granate', 140, 990),
    suelo(556, 176, 1100, op=.2, h=22), suelo(738, 210, 1100, op=.2, h=22),
    pie_en('vaso', 565, 1102, 158), pie_en('choco', 726, 1104, 228),
    txt('t', 'Te esperamos bajo el toldo granate.', 40, 'crema', 96, 1150),
    pincel(5, 'sol'),
    aviso('crema', True))

# ───────────── B) Fin de año ─────────────
def rayos(cx, cy, r0, color, angulos, largo=(96, 56), grosor=20):
    out = ''
    for i, a in enumerate(angulos):
        l = largo[i % 2]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out += trazo(f'M{cx + r0*c:.0f},{cy + r0*s:.0f} L{cx + (r0+l)*c:.0f},{cy + (r0+l)*s:.0f}', color, grosor)
    return out

pieza('2026-12-31-fin-de-ano', 'azul',
    txt('d', 'Último café<br>de 2026.', 150, 'hondo', 96, 100),
    svg(rayos(540, 862, 350, 'sol', [180, 202.5, 225, 247.5, 270, 292.5, 315, 337.5, 360])),
    caja(0, 950, 1080, 400, 'crema'),
    txt('m', '¡feliz año!', 74, 'hondo', y=436, r=100, extra='transform:rotate(-6deg);'),
    suelo(196, 336, 972, h=38), suelo(540, 364, 972, h=38),
    pie_en('vaso', 210, 976, 310), pie_en('choco', 505, 982, 420),
    txt('d', 'Primera galleta<br>de 2027.', 92, 'granate', 96, 1062),
    logo('granate', y=1150, w=200, r=96),
    aviso('hondo', True))

pieza('2026-12-31-fin-de-ano-historia', 'azul',
    logo('tinta', 395, 250, 290),
    txt('d', 'Último café<br>de 2026.', 150, 'hondo', 0, 438, w=1080, extra='text-align:center;'),
    caja(0, 1270, 1080, 650, 'crema'),
    svg(rayos(540, 1222, 392, 'sol', [180, 202.5, 225, 247.5, 270, 292.5, 315, 337.5, 360], (90, 50)), h=1920),
    suelo(178, 354, 1290, h=42), suelo(540, 390, 1290, h=42),
    pie_en('vaso', 190, 1294, 330), pie_en('choco', 505, 1302, 440),
    txt('d', 'Primera galleta<br>de 2027.', 106, 'granate', 0, 1322, w=1080, extra='text-align:center;'),
    txt('m', '¡feliz año!', 66, 'granate', 0, 1547, w=1080, extra='text-align:center;transform:rotate(-4deg);'),
    aviso('granate', True, 1636, centro=True),
    alto_px=1920)

# ───────────── C) Enero ─────────────
pieza('2027-01-05-choco-chips', 'crema',
    caja(0, 0, 1080, 850, 'azul', 0, 'border-radius:0 0 40px 40px;'),
    prod('choco', 190, 90, 750, 0, 16),
    pegatina('2,80 €', 752, 680, 250, 'la galleta', 8),
    txt('d', 'Choco<br>chips', 180, 'granate', 96, 894),
    txt('m', '¡recién horneada!', 56, 'granate', y=1064, r=96, extra='transform:rotate(-6deg);'),
    logo('granate', y=1150, w=200, r=96),
    aviso('granate'))

pieza('2027-01-07-choco-o-lotus', 'granate',
    txt('r', 'Pregunta seria', 36, 'sol', 96, 110),
    txt('d', '¿Equipo choco<br>o equipo Lotus?', 112, 'crema', 96, 172),
    prod('choco', -104, 478, 610, -8, 14),
    prod('lotus', 574, 494, 590, 10, 14),
    f'<div class="d txt" style="{pos(470, 710, 140, 140)}border-radius:50%;background:{C["sol"]};border:7px solid #fff;box-shadow:4px 6px 0 {C["hondo"]};color:{C["hondo"]};font-size:92px;display:flex;align-items:center;justify-content:center"><span style="margin-top:-14px">o</span></div>',
    tag('Choco', 140, 1078, 'crema', 'hondo', 40, -4),
    tag('Lotus', 700, 1066, 'sol', 'hondo', 40, 4),
    txt('t', 'Vota en los comentarios.', 38, 'crema', 96, 1196),
    logo('crema', y=1164, w=174, r=96),
    aviso('crema', True))

pieza('2027-01-08-oferta-3', 'sol',
    txt('r', 'Combínalos como quieras', 38, 'hondo', 96, 118),
    solete('tinta', 790, 196, 220),
    txt('d', '3 por<br>3,45 €', 240, 'granate', 96, 190),
    caja(0, 1100, 1080, 250, 'granate'),
    suelo(100, 230, 1100, h=36), suelo(330, 310, 1100, h=36), suelo(610, 390, 1100, h=36),
    pie_en('lata', 136, 1100, 172, -0), pie_en('bolsa', 350, 1100, 275), pie_en('chocolatina', 640, 1100, 344),
    txt('m', '…a elegir', 70, 'granate', y=690, r=110, extra='transform:rotate(-12deg);'),
    txt('t', 'bebida + snack + dulce', 42, 'crema', 96, 1172, extra='letter-spacing:.02em;'),
    logo('crema', y=1148, w=200, r=96),
    aviso('crema', True))

pieza('2027-01-10-lotus', 'azul',
    txt('r', 'Galleta artesana', 36, 'hondo', 96, 104),
    logo('tinta', y=88, w=200, r=96),
    prod('lotus', 156, 200, 776, 6, 18),
    txt('d', 'Lotus', 310, 'hondo', 96, 930),
    aviso('hondo'))

pieza('2027-01-12-pistacho', 'granate',
    txt('d', 'Pistacho', 214, 'crema', 96, 96),
    txt('r', 'Galleta artesana', 36, 'sol', 100, 334),
    prod('pistacho', 292, 440, 920, 0, 18),
    logo('crema', 96, 1150, 200),
    franja('hondo'), aviso('crema'))

def fila(y, hueca, desplaza):
    est = f'color:transparent;-webkit-text-stroke:4px {C["granate"]};' if hueca else ''
    return f'<div class="d repetida" style="{pos(desplaza, y)}font-size:236px;line-height:1;color:{C["granate"]};{est}">CAFÉ CAFÉ</div>'

pieza('2027-01-14-cafe', 'crema',
    fila(30, 0, -30), fila(268, 1, -190), fila(506, 0, -60), fila(744, 1, -220), fila(982, 0, -100),
    suelo(315, 450, 1106, h=44, op=.35),
    prod('vaso', 305, 1110 - round(alto('vaso', 470)), 470),
    caja(0, 1136, 1080, 214, 'granate'),
    txt('m', 'para llevar, claro', 62, 'crema', 96, 1168),
    logo('crema', y=1154, w=180, r=96),
    aviso('crema'))

pieza('2027-01-15-cafe-y-galleta', 'sol',
    txt('r', 'Café + galleta', 40, 'hondo', 96, 118),
    txt('t', 'por solo', 66, 'hondo', 96, 196),
    txt('d', '5 €', 380, 'granate', 86, 262),
    solete('tinta', 724, 110, 260),
    caja(0, 1100, 1080, 250, 'granate'),
    suelo(150, 420, 1100, h=42), suelo(530, 450, 1100, h=42),
    pie_en('vaso', 182, 1100, 344), pie_en('choco', 536, 1106, 450),
    txt('t', 'café + galleta', 42, 'crema', 96, 1172),
    logo('crema', y=1148, w=200, r=96),
    aviso('crema', True))

pieza('2027-01-17-para-llevar', 'crema',
    foto('../../../fotos-producto/vaso-calle.jpg', 48, 48, 984, 900, 984, 0, -170),
    txt('r', 'Pídelo y sigue', 34, 'granate', 96, 992),
    txt('d', 'Café para<br>llevar', 106, 'granate', 96, 1046),
    logo('granate', y=1132, w=210, r=96),
    aviso('granate'))

pieza('2027-01-19-semana-gris', 'granate',
    txt('d', 'Para una<br>semana gris.', 142, 'crema', 96, 104),
    txt('r', 'Café y Lotus', 36, 'sol', 100, 408),
    caja(0, 1120, 1080, 230, 'crema'),
    suelo(70, 380, 1140, h=42), suelo(420, 610, 1140, h=42),
    pie_en('vaso', 100, 1140, 330), pie_en('lotus', 420, 1150, 610),
    logo('granate', y=1146, w=200, r=96),
    aviso('granate', True))

def opcion(y, letra, nombre):
    return (caja(96, y, 888, 196, 'granate', 40) +
            f'<div class="d txt" style="{pos(132, y + 32, 132, 132)}border-radius:50%;background:{C["sol"]};color:{C["hondo"]};font-size:88px;display:flex;align-items:center;justify-content:center"><span style="margin-top:-8px">{letra}</span></div>' +
            txt('d', nombre, 108, 'crema', 310, y + 44))

pieza('2027-01-21-encuesta-sabor', 'crema',
    txt('r', 'Tres propuestas. Tú eliges.', 34, 'granate', 96, 112),
    txt('d', '¿Qué sabor<br>nuevo quieres?', 115, 'granate', 96, 174),
    opcion(478, 'A', 'Limón'), opcion(700, 'B', 'Avellana'), opcion(922, 'C', 'Canela'),
    txt('t', 'Comenta A, B o C.', 40, 'hondo', 96, 1188),
    logo('granate', y=1150, w=200, r=96))

pieza('2027-01-22-oferta-3', 'granate',
    foto(A + 'Fotos/kiosco-fachada.jpg', 48, 48, 984, 700, 1500, -375, -218),
    tag('Elige 3 y listo', 96, 716, 'crema', 'granate', 32, -3),
    txt('d', '3 por<br>3,45 €', 190, 'crema', 96, 816),
    solete('guino', 750, 840, 250),
    txt('r', 'bebida + snack + dulce', 36, 'sol', 100, 1204))

def fila_g(y, hueca, desplaza):
    est = f'color:transparent;-webkit-text-stroke:6px {C["hondo"]};' if hueca else ''
    return f'<div class="d repetida" style="{pos(desplaza, y)}font-size:250px;line-height:1;color:{C["hondo"]};{est}">GALLETAS</div>'

pieza('2027-01-24-galletas', 'azul',
    fila_g(10, 0, -40), fila_g(262, 1, -150), fila_g(514, 0, -90), fila_g(766, 1, -30), fila_g(1018, 0, -130),
    prod('pistacho', 70, 150, 530, -10, 16),
    prod('lotus', 500, 450, 520, 12, 16),
    prod('choco', 120, 730, 570, 4, 16),
    franja('hondo'), aviso('crema', True))

pieza('2027-01-28-solo-o-con-leche', 'crema',
    foto('../../../fotos-producto/vasos.jpg', 48, 48, 984, 750, 1240, -128, -522),
    txt('r', 'Encuesta de mostrador', 34, 'granate', 96, 828),
    txt('d', '¿Café solo<br>o con leche?', 126, 'granate', 96, 888),
    txt('t', 'Cuéntanoslo en comentarios.', 38, 'hondo', 96, 1198),
    logo('granate', y=1150, w=190, r=96),
    aviso('hondo', True))

pieza('2027-01-29-cafe-y-galleta', 'granate',
    caja(96, 96, 888, 700, 'crema', 0, 'border-radius:444px 444px 40px 40px;'),
    suelo(180, 350, 716, op=.2), suelo(496, 410, 716, op=.2),
    pie_en('vaso', 208, 716, 300), pie_en('choco', 500, 722, 400),
    solete('guino', 786, 96, 210),
    txt('r', 'Café + galleta', 40, 'sol', 96, 846),
    txt('d', 'por solo', 92, 'crema', 96, 898),
    txt('d', '5 €', 248, 'crema', 90, 1000),
    logo('crema', y=1134, w=230, r=96),
    aviso('crema', True))

pieza('2027-01-31-choco-chips', 'crema',
    txt('d', 'Choco<br>chips', 214, 'granate', 96, 100),
    prod('choco', -10, 560, 1420, -6, 22),
    pegatina('2,80 €', 744, 286, 234, 'la galleta', 8, C['hondo']),
    franja('granate'), aviso('crema'))

for nombre, (h, fondo, cuerpo) in PIEZAS.items():
    estilo = CSS + (f'.pieza{{height:{h}px}}' if h != 1350 else '')
    with open(f'{BASE}/{nombre}.html', 'w') as f:
        f.write(f'<!doctype html>\n<html lang="es"><head><meta charset="utf-8"><title>{nombre}</title>\n'
                f'<link rel="stylesheet" href="../../../../escritorio/app/fuentes/fuentes.css">\n<style>{estilo}</style></head>\n'
                f'<body><div class="pieza" style="background:{fondo}">\n{cuerpo}\n</div></body></html>\n')
print(len(PIEZAS), 'piezas')
