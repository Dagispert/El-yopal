"""Mezcla los efectos y los une al vídeo. Uso: python3 sonido.py <carpeta con los mp3>   (después de video.js)
Efectos: Epidemic Sound. Los mp3 no se guardan aquí: la licencia es por vídeo."""
import subprocess, sys, os, numpy as np
D, B, SR, DUR = sys.argv[1], os.path.dirname(os.path.abspath(__file__)), 48000, 18
V = B + '/../fin-de-ano-tiktok.mp4'
def lee(n, vel=1, corta=None):
    a = subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{n}.mp3','-af',f'asetrate={int(SR*vel)},aresample={SR}' if vel != 1 else 'anull','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    a = np.frombuffer(a, np.float32).reshape(-1, 2).copy()
    if corta:
        a = a[:int(corta*SR)]; f = min(len(a), int(.12*SR)); a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a / np.abs(a).max()
mez = np.zeros((SR*DUR, 2), np.float32)
def pon(n, t, g, vel=1, corta=None, pico=True):
    """pico=True: el golpe del sonido cae justo en t."""
    a = lee(n, vel, corta); i = int(t*SR) - (int(np.abs(a).max(1).argmax()) if pico else 0)
    if i < 0: a, i = a[-i:], 0
    a = a[:len(mez)-i]; mez[i:i+len(a)] += a*g
# 1 · cae la galleta y rebota
pon('swish', .18, .35)
for t, g in ((.31,.8),(.62,.4),(.77,.22)): pon('golpe', t, g, .85)
# mordiscos
for t, n, v in ((2.3,'boc1',1),(3.1,'boc2',.95),(3.9,'boc1',1.1),(4.7,'boc2',.85)):
    pon(n, t+.03, .95, v); pon('migas', t+.45, .3)
pon('boc1', 4.86, .6, .9)
pon('silbido', 5.4, .3, 1.35, 1.2, False)
# 2 · cuenta atrás, cada vez más aguda
for t, v in ((6.7,1),(7.6,1.12),(8.5,1.26)): pon('boom', t+.04, .8, v, .85); pon('pop', t+.06, .45, .8*v)
# 3 · galleta nueva
pon('boom', 9.44, .7, 1, 1.5); pon('confeti', 9.4, .8, 1, 2, False); pon('brillo', 9.5, .45, pico=False)
pon('campana', 9.75, .3); pon('brillo', 11.3, .16, .9, 2.8, False)
# 4 · toldo, vaso, galleta y cierre
pon('tela', 14, .5, 1, .6, False); pon('swish', 14.08, .3, .8); pon('golpe', 14.3, .45, .7)
for t in (14.42,14.54): pon('pop', t, .3)
pon('swish', 14.6, .3); pon('swish', 14.8, .3, 1.15)
pon('campana', 15.1, .45); pon('brillo', 15.05, .22, corta=2.8, pico=False)
mez = np.tanh(mez*1.1)*.9
r = subprocess.run(['ffmpeg','-y','-v','error','-i',V,'-f','f32le','-ar',str(SR),'-ac','2','-i','-','-map','0:v','-map','1:a','-c:v','copy','-af','volume=0dB,alimiter=limit=0.84:level=false','-c:a','aac','-b:a','256k','-t',str(DUR),'-movflags','+faststart',V+'.tmp.mp4'], input=mez.astype(np.float32).tobytes())
r.check_returncode(); os.replace(V+'.tmp.mp4', V)
