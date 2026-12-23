# Sonido del reel: efectos y musica sintetizados en codigo. Cabecera y mezcla de claude-animation-skills (Artem Novitckii, MIT).
import numpy as np, soundfile as sf, json
from scipy import signal
SR = 44100
import json as _j, os as _os
WARP = _j.load(open('audio/warp.json')) if _os.path.exists('audio/warp.json') else None
def toNew(x):
    if not WARP: return x
    A = WARP['anchors']
    if x <= A[0][0]: return x - A[0][0] + A[0][1]
    for i in range(len(A) - 1):
        if x <= A[i + 1][0]: k = (x - A[i][0]) / (A[i + 1][0] - A[i][0]); return A[i][1] + k * (A[i + 1][1] - A[i][1])
    return x - A[-1][0] + A[-1][1]
TAIL = 2.0                                  # segundos de tarjeta de cierre (igual que window.TAIL en web/marca.js)
DUR = (WARP['new_end'] + 0.6 if WARP else 29.4) + TAIL + 0.6
N = int(DUR * SR)
rng = np.random.default_rng(3)
def T(n): return np.arange(n) / SR
def env(n, a=.005, d=.2, curve=4):
    t = T(n); e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) * curve / max(d, 1e-4)); return e
def place(buf, x, at, g=1.0):
    i = int(toNew(at) * SR); j = min(len(buf), i + len(x))
    if i < 0 or i >= len(buf): return
    buf[i:j] += x[:j - i] * g
def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi / (SR / 2), .99)], 'band'); return signal.lfilter(b, a, x)
def lp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'low'); return signal.lfilter(b, a, x)
def hp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'high'); return signal.lfilter(b, a, x)

# ---------------- SFX ----------------
def whoosh(dur=.35, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); t = T(n)
    lo, hi = bp(x, 250, 1200), bp(x, 1500, 6000); k = np.linspace(0, 1, n) if up else np.linspace(1, 0, n)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return (lo * (1 - k) + hi * k) * e * 1.6
def thud(f0=70, dur=.35, g=1):
    n = int(dur * SR); t = T(n); f = f0 * (1 + 1.5 * np.exp(-t * 30))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    x += lp(rng.standard_normal(n), 900) * np.exp(-t * 40) * .6
    return x * g
def clang(f0=520, dur=1.0):
    n = int(dur * SR); t = T(n); x = np.zeros(n)
    for k, (r, a, d) in enumerate([(1, 1, 5), (2.76, .6, 7), (5.4, .4, 10), (8.9, .25, 14), (1.5, .5, 6)]):
        x += a * np.sin(2 * np.pi * f0 * r * t + k) * np.exp(-t * d)
    x += hp(rng.standard_normal(n), 2000) * np.exp(-t * 60) * .8
    return x * .5 + thud(90, dur, .7)[:n]
def pluck(f, dur=.5, bright=.5):
    n = int(dur * SR); p = int(SR / f); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = bright * buf[i % p] + (1 - bright) * .5 * (buf[i % p] + buf[(i + 1) % p]) * .996 if False else .5 * (buf[i % p] + buf[(i + 1) % p]) * .995
    return out
def chime(f=1760, dur=.8):
    n = int(dur * SR); t = T(n)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.01 * t) + .3 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 6) * np.minimum(1, t / .003) * .5
def sparkle_sfx():
    out = np.zeros(int(.7 * SR))
    for i, f in enumerate([2093, 2637, 3136, 4186]): place(out, chime(f, .5) * .5, i * .05)
    return out
def tick(): n = int(.04 * SR); t = T(n); return hp(rng.standard_normal(n), 3000) * np.exp(-t * 200) * .8 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 150) * .4
def pop(f=600):
    n = int(.12 * SR); t = T(n); fr = f * (1 + 2 * t * 10); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 40)
def boing(f=220, dur=.5):
    n = int(dur * SR); t = T(n); fr = f * (1 + .35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3)) * (1 + t)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 5) * .6
def tweet():
    out = np.zeros(int(1.2 * SR))
    for i in range(4):
        n = int(.1 * SR); t = T(n); fr = 3200 + 900 * np.sin(2 * np.pi * 30 * t)
        place(out, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / .1) * .25, i * .25)
    return out
def scribble(dur=.18):
    n = int(dur * SR); t = T(n); return bp(rng.standard_normal(n), 1500, 6000) * (0.5 + .5 * np.sin(2 * np.pi * 30 * t)) * np.sin(np.pi * t / dur) * .5
def riser(dur=2.8):
    n = int(dur * SR); t = T(n); f = 200 * (2 ** (t / dur * 2.5))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + bp(rng.standard_normal(n), 800, 5000) * .3 * (t / dur)
    return x * (t / dur) ** 2
def waves(dur):
    n = int(dur * SR); t = T(n); x = lp(rng.standard_normal(n), 700, 2)
    return x * (0.5 + .5 * np.sin(2 * np.pi * t / 4.5) ** 2) * .5
def heartbeat():
    out = np.zeros(int(.8 * SR)); place(out, thud(55, .3, .8), 0); place(out, thud(50, .3, .6), .22); return out

# ================= Stones · «Tres cifras, una junta»: efectos y musica =================
sfx = np.zeros(N)
for w in [3.80, 6.22, 8.46, 11.02, 18.54, 23.26, 25.26]: place(sfx, whoosh(.36), w - .22, .32)       # barridos entre planos
# A: las tres tarjetas asoman
for k, (at, f) in enumerate([(2.25, 500), (2.55, 560), (2.85, 630)]): place(sfx, pop(f), at, .4)
# B, C, D: cada area levanta su cifra
place(sfx, pop(700), 5.66, .5); place(sfx, sparkle_sfx(), 5.72, .22)
place(sfx, pop(560), 7.96, .5)
place(sfx, pop(440), 10.44, .5); place(sfx, thud(70, .3, .5), 10.5)
# E: la discusion sube y revienta en «la razon»
for i in range(14): place(sfx, scribble(.12), 12.7 + i * .13, .22 + i * .012)
place(sfx, boing(260, .4), 14.5, .35); place(sfx, thud(60, .4, .7), 14.52)
# F: teclean y aparece cada archivo
for i in range(22): place(sfx, tick(), 16.35 + i * .09, .16)
for k, at in enumerate([16.38, 16.68, 16.98]): place(sfx, pop(480 + k * 60), at, .32)
# G: la base aparece y cada flecha llega
place(sfx, chime(1046, 1.2), 19.2, .32)
for at, f in [(20.74, 1320), (21.44, 1480), (22.69, 1760)]: place(sfx, tick(), at, .5); place(sfx, chime(f, .7), at, .22)
place(sfx, sparkle_sfx(), 22.78, .3)
# H, I: una cifra; decidir; cierre
place(sfx, sparkle_sfx(), 23.85, .32)
place(sfx, chime(1568, 1.0), 28.4, .25)

# ---- musica: pizzicato sobrio en do mayor, 96 pulsos ----
def midi(m): return 440 * 2 ** ((m - 69) / 12)
_c = {}
def pizz(m, dur=.5, g=1.0):
    k = (m, round(dur, 2))
    if k not in _c:
        x = pluck(midi(m), dur); n = len(x); t = T(n)
        x = bp(x, 170, 3200) * np.exp(-t * 6.5)
        _c[k] = x / (np.max(np.abs(x)) + 1e-9)
    return _c[k] * g
def campana(m, dur=1.1, g=1.0):
    n = int(dur * SR); t = T(n); f = midi(m)
    x = np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
    return x * np.exp(-t * 3.6) * np.minimum(1, t / .002) * .5 * g
def colchon(ms, dur, g=1.0):
    n = int(dur * SR); t = T(n); x = np.zeros(n)
    for m in ms:
        for d in (-.004, 0, .005):
            ph = np.cumsum(midi(m) * (1 + d) * (1 + .003 * np.sin(2 * np.pi * 5 * t))) / SR; x += 2 * (ph % 1) - 1
    x = lp(x / (len(ms) * 3), 1000); e = np.minimum(1, t / .5) * np.minimum(1, (dur - t) / .5)
    return x * e * g
music = np.zeros(N)
BEAT = 60 / 96
PROG = [(36, (60, 64, 67)), (33, (57, 60, 64)), (41, (60, 65, 69)), (43, (59, 62, 67))]      # Do  La m  Fa  Sol
def paso(t0, t1, g=1.0, arp=True, bajo=True):
    t = t0; bar = 0
    while t < t1 - .05:
        root, ch = PROG[bar % 4]
        if bajo: place(music, pizz(root + 12, .55, .9), t, g); place(music, pizz(root + 19, .5, .6), t + 2 * BEAT, g)
        if arp:
            for b, m in enumerate([ch[0], ch[1], ch[2], ch[1]]):
                if t + (b + .5) * BEAT < t1: place(music, pizz(m, .35, .4), t + (b + .5) * BEAT, g)
        t += 4 * BEAT; bar += 1
paso(0, 11.0, .8)                                   # A-D: planteamiento ligero
paso(11.02, 14.5, 1.0); 
for i in range(10): place(music, pizz([48, 51, 54][i % 3], .25, .5), 12.2 + i * .22, .6)             # E: tension que sube
place(music, colchon((45, 52, 57), 3.6, .35), 15.05)                                                 # F: el giro, casi en silencio
for k in range(5): place(music, pizz([45, 52][k % 2], .6, .5), 15.3 + k * BEAT * 1.4)
paso(18.54, 23.2, .7, arp=False)                                                                     # G: el mecanismo
for k, m in enumerate([60, 64, 67, 72, 76, 79, 84]): place(music, campana(m, .9, .26 + k * .02), 19.4 + k * .5)
paso(23.26, 28.6, 1.0)                                                                               # H-I: resolucion
for k, m in enumerate([72, 76, 79]): place(music, campana(m, 1.0, .3), 23.6 + k * .3)
place(music, colchon((48, 55, 60, 64), 2.6, .5), 28.75)                                              # cierre
for m in (60, 64, 67, 72): place(music, pizz(m - 12, .9, .5), 28.9); place(music, campana(m + 12, 1.6, .22), 28.9)
music = lp(music, 6000)

# ---------------- VO + mix ----------------
vo, vsr = sf.read('audio/vo.wav')
if vo.ndim > 1: vo = vo.mean(1)
vo = signal.resample_poly(vo, SR, vsr)
vo = hp(vo, 90)
# gentle compression
envv = np.abs(signal.hilbert(vo)); envv = lp(envv, 20)
gain = np.where(envv > .15, (.15 / np.maximum(envv, 1e-6)) ** .4, 1.0); vo = vo * gain
vo = vo / np.max(np.abs(vo)) * .9
VO = np.zeros(N); VO[:min(N, len(vo))] = vo[:N]
# duck music under VO
venv = lp(np.abs(VO), 6); vtrack = np.clip(venv / .05, 0, 1)
duck = 1 - .55 * vtrack
mixL = VO * 1.0 + music * .22 * duck + sfx * .7
mixR = mixL.copy()
out = np.stack([mixL, mixR], 1)
fade = np.ones(N); fl = int(.5 * SR); fade[-fl:] = np.linspace(1, 0, fl); out *= fade[:, None]
pk = np.max(np.abs(out)); out = out / pk * .89
sf.write('audio/mix.wav', out, SR)
print('done', out.shape, 'rms dB', 20 * np.log10(np.sqrt(np.mean(out ** 2))))
