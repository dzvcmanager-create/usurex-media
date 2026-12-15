"""Sonido de 'El pedido robado': base de rock propia (guitarra distorsionada, bajo, batería) + efectos.
Uso: sonido_pedido.py  -> pedido_mezcla.wav (voces + música + efectos, 48 kHz estéreo, -14 LUFS)"""
import numpy as np, soundfile as sf, json, re, subprocess
from scipy.signal import butter, sosfilt
sr = 48000; rng = np.random.default_rng(11)
d = open('pedido_datos.js').read()
V = json.loads(re.search(r'const V=(.*?),EN=', d).group(1)); FIN = float(re.search(r'FIN=([\d.]+)', d).group(1))
N = int(sr * (FIN + .2)); v = lambda i: V[i][0]
mus = np.zeros((N, 2)); fx = np.zeros((N, 2))
T = lambda s: np.arange(int(sr * s)) / sr
def fil(x, lo, hi=None, o=2): return sosfilt(butter(o, [lo, hi] if hi else lo, 'band' if hi else ('high' if lo < 0 else 'low'), fs=sr, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=sr, output='sos'), x)
def put(b, t, x, g=1, pan=0):
    i = int(t * sr)
    if i < 0 or i >= N: return
    n = min(len(x), N - i); b[i:i + n, 0] += x[:n] * g * np.sqrt((1 - pan) / 2); b[i:i + n, 1] += x[:n] * g * np.sqrt((1 + pan) / 2)
H = lambda n: 440 * 2 ** ((n - 69) / 12)
# ---------- instrumentos ----------
def gtr(root, dur, mute=False):              # power chord distorsionado (raíz + quinta + octava), 2 cuerdas desafinadas
    t = T(dur); x = 0
    for n, a in ((root, 1), (root + 7, .8), (root + 12, .55)):
        for dt in (-.08, .08):
            f = H(n + dt); x = x + a * (2 * ((t * f) % 1) - 1)
    env = np.exp(-t * (18 if mute else 1.1)) * np.minimum(1, t / .004)
    x = np.tanh(x * env * (5 if mute else 7)) * .5
    x = hp(fil(x, 4200, o=4), 90)
    return x * np.minimum(1, (dur - t) / .03 + 0)
def bajo(n, dur):
    t = T(dur); x = 2 * ((t * H(n)) % 1) - 1
    return np.tanh(fil(x, 700, o=2) * 2.2) * np.exp(-t * 1.5) * np.minimum(1, t / .005) * np.minimum(1, (dur - t) / .02)
def bombo():
    t = T(.4); return np.sin(2 * np.pi * (48 * t + 3.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 9) * np.minimum(1, t / .002)
def caja():
    t = T(.28); return (fil(rng.normal(size=len(t)), 1500, 8000) * .9 * np.exp(-t * 16) + .6 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28))
def hat(op=False):
    t = T(.35 if op else .07); return hp(rng.normal(size=len(t)), 7000) * np.exp(-t * (9 if op else 60))
def crash(d=2.2):
    t = T(d); return hp(rng.normal(size=len(t)), 4500) * np.exp(-t * 1.8) * .7
# ---------- efectos ----------
def caja_reg():                               # "cha-ching": golpe del cajón + dos campanitas metálicas
    x = np.zeros(int(sr * 1.4)); t = T(.06); x[:len(t)] += fil(rng.normal(size=len(t)), 800, 4000) * np.exp(-t * 60) * .9
    for k, (f0, dl) in enumerate(((2100, .07), (2650, .2))):
        t = T(1.1); b = sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * dk) for m, a, dk in ((1, 1, 4), (2.76, .5, 7), (5.4, .25, 11)))
        i = int(dl * sr); x[i:i + len(t)] += b * .55 * np.minimum(1, t / .002)
    return x
def glitch(d=.45):
    n = int(sr * d); x = rng.normal(size=n); step = np.repeat(rng.integers(0, 2, n // 600 + 1), 600)[:n]
    q = np.round(np.sin(2 * np.pi * 60 * T(d)) * 4) / 4
    return (fil(x, 300, 6000) * step * .6 + q * .3) * np.linspace(1, 0, n) ** .5
def whoosh(d=.45, up=True):
    n = int(sr * d); x = rng.normal(size=n); o = np.zeros(n); k = 10
    for j in range(k):
        c = 400 * (12 ** (j / (k - 1) if up else 1 - j / (k - 1))); w = np.clip(1 - abs(np.linspace(0, k - 1, n) - j), 0, 1); o += fil(x, c * .7, min(c * 1.5, 20000)) * w
    return o * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6
def popf(q=520):
    t = T(.14); return np.sin(2 * np.pi * (q * t + q * 3 * t * t)) * np.exp(-t * 30)
def error():
    t = T(.38); return np.tanh(3 * np.sign(np.sin(2 * np.pi * 110 * t)) * .3 + np.sin(2 * np.pi * 116 * t)) * np.exp(-t * 4) * np.minimum(1, t / .005) * .5
def ding(q=1318):
    t = T(.7); return (np.sin(2 * np.pi * q * t) + .4 * np.sin(2 * np.pi * q * 2 * t)) * np.exp(-t * 7) * np.minimum(1, t / .003)
def wa():                                     # burbuja de mensaje (propia)
    t = T(.3); return np.sin(2 * np.pi * (520 * t + 900 * t * t)) * np.exp(-t * 14) * np.minimum(1, t / .004)
def tecla():
    t = T(.035); return hp(rng.normal(size=len(t)), 2500) * np.exp(-t * 140)
def boom(d=1.4):
    t = T(d); return np.sin(2 * np.pi * (36 * t + 3 * (1 - np.exp(-t * 8)))) * np.exp(-t * 2.8) * np.minimum(1, t / .004)
# ---------- música: rock grunge en Mi, 104 bpm ----------
bpm = 104; q = 60 / bpm; prog = [40, 43, 45, 43]   # E5 G5 A5 G5
def seccion(a, b, modo, g=1):
    t = a; k = 0
    while t < b - .05:
        root = prog[(k // 8) % 4]; dur = min(q / 2, b - t)
        if modo in ('full', 'mute'):
            put(mus, t, gtr(root, dur + .02, mute=(modo == 'mute' or k % 8 not in (0, 3, 6))), .32 * g, -.45)
            put(mus, t + .012, gtr(root, dur + .02, mute=(modo == 'mute' or k % 8 not in (0, 3, 6))), .32 * g, .45)
        put(mus, t, bajo(root - 12, dur + .01), .42 * g)
        if k % 4 == 0: put(mus, t, bombo(), .9 * g)
        if k % 8 == 5: put(mus, t, bombo(), .7 * g)
        if k % 4 == 2: put(mus, t, caja(), .55 * g, .05)
        put(mus, t, hat(k % 8 == 7), .13 * g, .3)
        t += q / 2; k += 1
seccion(0, v(1) - .2, 'full')
put(mus, 0, crash(), .5, -.2)
seccion(v(1) - .2, v(3) - .15, 'mute', .85)
put(mus, v(3) - .15, crash(), .45, .2); put(mus, v(3) - .15, gtr(40, 2.6), .55)   # golpe abierto al remate de REX
seccion(v(4) - .15, v(5) - .15, 'bass', .8)
put(mus, v(5) - .15, crash(), .45); seccion(v(5) - .15, v(7) - .3, 'full', .95)
put(mus, v(7) - .3, crash(3), .55); put(mus, v(7) - .3, gtr(40, 3.2), .6, -.3); put(mus, v(7) - .29, gtr(40, 3.2), .6, .3); put(mus, v(7) - .3, bajo(28, 3), .5)
# ---------- efectos sincronizados con la imagen ----------
put(fx, 0, caja_reg(), .95); put(fx, 0, glitch(), .5); put(fx, 0, boom(), .7)
b1 = v(0) + 1.72
put(fx, b1 + .1, whoosh(.5), .55, .4); put(fx, b1 + .78, caja_reg(), .45, .4)
for i, e in enumerate([v(1) - .25, v(2) - .15, v(3) - .12, v(4) - .15, v(5) - .12, v(6) - .12, v(7) - .3]):
    put(fx, e - .18, whoosh(.4, i % 2 == 0), .4, (-1) ** i * .3)
put(fx, v(3) - .12, boom(), .55)
put(fx, v(2) + 2.7, error(), .5)
a = v(4)
for k in range(25): put(fx, a + 1.15 + k * .06 + rng.uniform(0, .02), tecla(), .5, .1)
for k, dt in enumerate((2.9, 3.15, 3.4)): put(fx, a + dt + .05, popf(480 + k * 90), .45, -.3 + k * .3)
put(fx, a + 3.9, popf(380), .4); put(fx, a + 4.35, error(), .5)
a = v(5)
for k, dt in enumerate((.95, 2.25, 2.95)): put(fx, a + dt + .12, ding(1175 + k * 220), .35)
put(fx, a + 4.4, wa(), .55, .3); put(fx, a + 5.05, wa(), .55, -.3)
a = v(6)
for k in range(17): put(fx, a + 1.2 + k * .055 + rng.uniform(0, .02), tecla(), .45, -.1)
put(fx, a + 3.4 + .4, popf(700), .5); put(fx, a + 3.4 + .42, ding(1568), .3)
put(fx, v(7) + .75, whoosh(.55), .6)
# ---------- música real (opcional): si existe musica_fondo.mp3 reemplaza la base sintetizada ----------
import os, sys
MF = sys.argv[1] if len(sys.argv) > 1 else None
if MF and os.path.exists(MF):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', MF, '-ar', '48000', '-ac', '2', '_mf.wav'], check=True)
    m, _ = sf.read('_mf.wav', dtype='float32'); off = int(sr * float(sys.argv[2] if len(sys.argv) > 2 else 0))
    m = m[off:off + N]; m = np.pad(m, ((0, max(0, N - len(m))), (0, 0)))
    m = m / (np.sqrt((m ** 2).mean()) + 1e-9) * .09            # nivel base de la pista
    fi = int(sr * .25); m[:fi] *= np.linspace(0, 1, fi)[:, None]
    mus = m; REAL = True
else:
    REAL = False
# ---------- mezcla: voces al frente, música baja cuando hablan ----------
voz, s0 = sf.read('pedido_voces.wav', dtype='float32'); voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
env = np.abs(voz); k = int(sr * .02); env = np.convolve(env, np.ones(k) / k, 'same')
duck = np.where(env > .01, (.22 if REAL else .3), 1.0); a_ = np.exp(-1 / (sr * .08))
duck = sosfilt(butter(1, 4, 'low', fs=sr, output='sos'), duck)
mus *= (duck * (1.0 if REAL else .55))[:, None]
if not REAL: mus = np.tanh(mus * 1.2) / 1.2
mezcla = mus + fx * .55 + np.stack([voz, voz], 1) * 1.0
fade = np.ones(N); nf = int(sr * .6); fade[-nf:] = np.linspace(1, 0, nf); mezcla *= fade[:, None]
sf.write('pedido_mezcla_pre.wav', mezcla / max(1, np.abs(mezcla).max()) * .9, sr, subtype='PCM_24')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'pedido_mezcla_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', 'pedido_mezcla.wav'], check=True)
print('ok', round(N / sr, 2), 's')
