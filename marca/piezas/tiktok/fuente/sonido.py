"""Mezcla los efectos y los une al vídeo. Uso: python3 sonido.py <carpeta con los mp3>   (después de video.js)
Efectos: Epidemic Sound. Los mp3 no se guardan aquí: la licencia es por vídeo."""
import subprocess, sys, os, numpy as np
D, B, SR, DUR = sys.argv[1], os.path.dirname(os.path.abspath(__file__)), 48000, 18
V = B + '/../fin-de-ano-tiktok.mp4'
def lee(n, vel=1, desde=0, dura=None, sube=0, baja=.12, rms=None):
    a = subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{n}.mp3','-af',f'aresample={SR},asetrate={int(SR*vel)},aresample={SR}' if vel != 1 else 'anull','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    a = np.frombuffer(a, np.float32).reshape(-1, 2)[int(desde*SR):].copy()
    if dura:
        a = a[:int(dura*SR)]; f = min(len(a), int(baja*SR)); a[-f:] *= np.linspace(1, 0, f)[:, None]**1.5
    if sube: a[:int(sube*SR)] *= np.linspace(0, 1, int(sube*SR))[:, None]
    return a*(rms/np.sqrt((a**2).mean())) if rms else a/np.abs(a).max()
mez = np.zeros((SR*DUR, 2), np.float32)
def pon(n, t, g=1, golpe=True, **k):
    """golpe=True: el pico del sonido cae justo en t."""
    a = lee(n, **k); i = int(t*SR) - (int(np.abs(a).max(1).argmax()) if golpe else 0)
    if i < 0: a, i = a[-i:], 0
    a = a[:len(mez)-i]; mez[i:i+len(a)] += a*g
# fondo de cafetería, muy bajo, en la primera y la última escena
pon('cafe', 0, golpe=False, desde=100, dura=7.2, sube=.2, baja=1, rms=.022)
pon('cafe', 13.4, golpe=False, desde=112, dura=4.6, sube=1, baja=.6, rms=.026)
# 1 · la galleta cae en el plato
for t, g in ((.31,.6),(.62,.25),(.77,.12)): pon('plato', t, g)
# mordiscos
for t, n, v in ((2.3,'boc1',1),(3.1,'boc2',.95),(3.9,'boc1',1.1),(4.7,'boc2',.85)):
    pon(n, t+.03, .95, vel=v); pon('migas', t+.45, .3)
pon('boc1', 4.86, .6, vel=.9)
pon('mmm', 5.2, .28, golpe=False)
# 2 · tres campanadas
for t in (6.7, 7.6, 8.5): pon('campana', t, .5, golpe=False, dura=4.5, baja=2.5)
# 3 · corcho, gente y fuegos a lo lejos
pon('corcho', 9.43, .85)
pon('gente', 9.4, .5, golpe=False, desde=1.2, dura=5.2, sube=.25, baja=2)
pon('fuegos', 9.75, .22, golpe=False, desde=3.4, dura=4.4, baja=1.5)
# 4 · puerta del kiosco, vaso y galleta
pon('puerta', 14.05, .4, golpe=False, desde=.35)
pon('taza', 14.78, .6); pon('plato', 15.05, .5)
r = subprocess.run(['ffmpeg','-y','-v','error','-i',V,'-f','f32le','-ar',str(SR),'-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-af','volume=0dB,alimiter=limit=0.84:level=false','-c:a','aac','-b:a','256k','-t',str(DUR),'-movflags','+faststart',V+'.tmp.mp4'], input=mez.astype(np.float32).tobytes())
r.check_returncode(); os.replace(V+'.tmp.mp4', V)
