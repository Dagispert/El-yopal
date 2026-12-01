"""Piezas de redes y cartelería de El Yopal (para el manual)."""
import os, sys
S = sys.argv[1]; R = sys.argv[2]
A = S + "/ds/project/assets"; I = S + "/ilustra"; P = S + "/manual-img"; F = R + "/marca/fotos-producto"; O = S + "/piezas"
os.makedirs(O, exist_ok=True)
G, H, C, SOL, AZ, T = "#8C1D2F", "#4A0E18", "#FFF4E2", "#FFC83D", "#6F8FCF", "#2B1014"
f = lambda p: "file://" + p
ilu = lambda n, m: f(f"{I}/{n}-{m}.svg")
LOGO_G, LOGO_C, LOGO_T = f(A + "/Logos/logotipo-granate.svg"), f(A + "/Logos/logotipo-crema.svg"), f(A + "/Logos/logotipo-tinta.svg")
ICONO = f(A + "/Logos/icono-pequeno.svg"); SOLF = f(A + "/Mascota/solete-feliz.svg"); SOLG = f(A + "/Mascota/solete-guino.svg")

def patron(w, h, modo, paso=150, tam=110, op=1):
    names = ["galleta", "vaso", "solete-linea", "kiosco", "lata", "revistas", "bolsa-snacks", "pizarra"]
    out = ""
    for row in range(h // paso + 2):
        for col in range(w // paso + 2):
            n = names[(row * 3 + col) % len(names)]
            x = col * paso - 40 + (paso // 2 if row % 2 else 0); y = row * paso - 30
            r = [-12, 8, -4, 10, -8, 5][(row + col) % 6]
            out += f'<img src="{ilu(n, modo)}" style="position:absolute;left:{x}px;top:{y}px;width:{tam}px;opacity:{op};transform:rotate({r}deg)">'
    return out

piezas = {}

# 1. Perfil de Instagram
grid = ["tipo-galletas.png", "VASOS", "producto-choco.png", "oferta.png", "foto-kiosco.png", "producto-lotus.png", "CALLE", "tipo-cafe.png", "foto-revistas.png"]
celdas = ""
for g in grid:
    src = f(F + "/vasos.jpg") if g == "VASOS" else f(F + "/vaso-calle.jpg") if g == "CALLE" else f(P + "/" + g)
    celdas += f'<div style="aspect-ratio:4/5;overflow:hidden;background:#eee"><img src="{src}" style="width:100%;height:100%;object-fit:cover;display:block"></div>'
dest = ""
for nombre, n in [("Carta", "vaso"), ("Galletas", "galleta"), ("Combo", "bolsa-snacks"), ("El kiosco", "kiosco"), ("Revistas", "revistas")]:
    dest += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:10px"><div style="width:120px;height:120px;border-radius:60px;background:{G};'
             f'box-shadow:0 0 0 4px #fff,0 0 0 6px #ddd;display:grid;place-items:center"><img src="{ilu(n, "linea-crema")}" style="width:84px"></div>'
             f'<span style="font:500 22px Figtree;color:{T}">{nombre}</span></div>')
piezas["perfil"] = (1000, 1560, "#FFFFFF", f'''
<div style="padding:40px 36px 0">
 <div style="display:flex;align-items:center;gap:40px">
  <img src="{f(A + '/Logos/avatar-perfil.svg')}" style="width:190px;height:190px;border-radius:95px">
  <div style="display:flex;gap:56px;font:500 24px Figtree;color:{T};text-align:center">
   <div><b style="display:block;font-size:34px">142</b>publicaciones</div><div><b style="display:block;font-size:34px">1.240</b>seguidores</div><div><b style="display:block;font-size:34px">310</b>seguidos</div></div>
 </div>
 <p style="margin:26px 0 0;font:800 28px Figtree;color:{T}">El Yopal · Urban Express</p>
 <p style="margin:8px 0 0;font:400 26px/1.4 Figtree;color:{T}">Café recién hecho y galletas artesanas ☕🍪<br>Tu parada de cada día bajo el toldo granate<br>Combo: 3 productos por 3,45 €</p>
 <div style="display:flex;gap:30px;margin:34px 0 30px">{dest}</div>
</div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:4px">{celdas}</div>''')

# 2. Historia sobre el patrón
piezas["historia-patron"] = (1080, 1920, C, patron(1080, 1920, "linea", 170, 120, .9) + f'''
<div style="position:absolute;left:110px;right:110px;top:560px;background:{C};border-radius:48px;box-shadow:0 0 0 18px {C};padding:70px 60px;text-align:center;border:5px solid {G}">
 <p style="margin:0;font:800 34px Figtree;letter-spacing:.14em;color:{G}">HOY EN EL MOSTRADOR</p>
 <p style="margin:24px 0 0;font:900 150px/0.95 Sansita;color:{G}">Galleta<br>de Lotus</p>
 <div style="margin:44px auto 0;width:250px;height:250px;border-radius:125px;background:{SOL};display:grid;place-items:center;transform:rotate(-8deg);box-shadow:5px 6px 0 {H}"><span style="font:900 72px Sansita;color:{H}">2,80 €</span></div>
</div>
<div style="position:absolute;left:50%;bottom:180px;width:480px;padding:34px 40px;background:{C};border-radius:40px;border:5px solid {G};transform:translateX(-50%)"><img src="{LOGO_G}" style="width:100%;display:block"></div>''')

# 3. Historia de horario
piezas["historia-horario"] = (1080, 1920, G, patron(1080, 1920, "linea-crema", 170, 120, .18) + f'''
<img src="{LOGO_C}" style="position:absolute;left:50%;top:260px;width:560px;transform:translateX(-50%)">
<div style="position:absolute;left:120px;right:120px;top:700px;color:{C};font-family:Figtree">
 <p style="margin:0 0 40px;font:900 110px/1 Sansita;color:{SOL};text-align:center">Horario</p>
 <div style="display:flex;justify-content:space-between;border-top:3px solid rgba(255,244,226,.5);padding:28px 0;font:500 44px Figtree"><span>Lunes a viernes</span><b>[7:30 – 20:00]</b></div>
 <div style="display:flex;justify-content:space-between;border-top:3px solid rgba(255,244,226,.5);padding:28px 0;font:500 44px Figtree"><span>Sábados</span><b>[9:00 – 14:00]</b></div>
 <div style="display:flex;justify-content:space-between;border-top:3px solid rgba(255,244,226,.5);border-bottom:3px solid rgba(255,244,226,.5);padding:28px 0;font:500 44px Figtree"><span>Domingos</span><b>[cerrado]</b></div>
</div>
<img src="{SOLF}" style="position:absolute;left:50%;bottom:150px;width:300px;transform:translateX(-50%) rotate(-6deg)">''')

# 4. Cartel del combo (A3 vertical, para el caballete)
combo = lambda n, t: (f'<div style="display:flex;flex-direction:column;align-items:center;gap:18px"><div style="width:210px;height:210px;border-radius:105px;background:{C};border:6px solid {H};display:grid;place-items:center">'
                     f'<img src="{ilu(n, "linea")}" style="width:150px"></div><span style="font:800 34px Figtree;letter-spacing:.12em;color:{H}">{t}</span></div>')
plus = f'<span style="font:900 100px Sansita;color:{G};margin-top:40px">+</span>'
piezas["cartel-combo"] = (1240, 1754, SOL, f'''
<p style="position:absolute;left:100px;top:110px;margin:0;font:800 44px Figtree;letter-spacing:.14em;color:{H}">COMBÍNALOS COMO QUIERAS</p>
<p style="position:absolute;left:96px;top:190px;margin:0;font:900 260px/0.88 Sansita;color:{G}">3 por<br>3,45 €</p>
<img src="{f(A + '/Mascota/solete-tinta.svg')}" style="position:absolute;right:60px;top:190px;width:250px;transform:rotate(12deg)">
<div style="position:absolute;left:100px;right:100px;top:880px;display:flex;justify-content:space-between">{combo("lata", "BEBIDA")}{plus}{combo("bolsa-snacks", "SNACK")}{plus}{combo("galleta", "DULCE")}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:330px;background:{G};display:flex;align-items:center;justify-content:space-between;padding:0 100px">
 <img src="{LOGO_C}" style="width:420px"><span style="font:400 64px 'Caveat Brush';color:{SOL};transform:rotate(-4deg)">elige 3 y listo</span></div>''')

# 5. Cartel de horario para la persiana o el cristal (A4 vertical)
piezas["cartel-horario"] = (1240, 1754, C, patron(1240, 1754, "linea", 170, 120, .25) + f'''
<div style="position:absolute;left:110px;right:110px;top:130px;bottom:130px;background:{C};border:6px solid {G};border-radius:40px;padding:90px 90px;display:flex;flex-direction:column;align-items:center">
 <img src="{LOGO_G}" style="width:640px">
 <p style="margin:40px 0 60px;font:800 38px Figtree;letter-spacing:.14em;color:{T}">CAFÉ · GALLETAS · KIOSCO</p>
 <div style="width:100%;font-family:Figtree;color:{T}">
  <div style="display:flex;justify-content:space-between;border-top:3px solid {G};padding:30px 0;font:500 46px Figtree"><span>Lunes a viernes</span><b style="font:900 52px Sansita;color:{G}">[7:30 – 20:00]</b></div>
  <div style="display:flex;justify-content:space-between;border-top:3px solid {G};padding:30px 0;font:500 46px Figtree"><span>Sábados</span><b style="font:900 52px Sansita;color:{G}">[9:00 – 14:00]</b></div>
  <div style="display:flex;justify-content:space-between;border-top:3px solid {G};border-bottom:3px solid {G};padding:30px 0;font:500 46px Figtree"><span>Domingos</span><b style="font:900 52px Sansita;color:{G}">[cerrado]</b></div>
 </div>
 <img src="{SOLF}" style="width:240px;margin-top:70px">
</div>''')

# 6. Portadas de destacadas
dests = ""
for nombre, n in [("Carta", "vaso"), ("Galletas", "galleta"), ("Combo", "bolsa-snacks"), ("El kiosco", "kiosco"), ("Revistas", "revistas"), ("Bebidas", "lata")]:
    dests += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:20px"><div style="width:230px;height:230px;border-radius:115px;background:{G};display:grid;place-items:center">'
              f'<img src="{ilu(n, "linea-crema")}" style="width:160px"></div><span style="font:800 28px Figtree;letter-spacing:.1em;color:{T}">{nombre.upper()}</span></div>')
piezas["destacadas"] = (1700, 400, "#FFFFFF", f'<div style="display:flex;justify-content:space-between;padding:40px 30px">{dests}</div>')

html = '''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sansita:wght@900&family=Figtree:wght@400;500;800&family=Caveat+Brush&display=swap">
<style>body{margin:0}.c{position:relative;overflow:hidden;margin-bottom:20px}</style></head><body>'''
for k, (w, h, bg, body) in piezas.items():
    html += f'<div class="c" id="{k}" style="width:{w}px;height:{h}px;background:{bg}">{body}</div>'
open(O + "/piezas.html", "w").write(html + "</body></html>")
print(" ".join(piezas))
