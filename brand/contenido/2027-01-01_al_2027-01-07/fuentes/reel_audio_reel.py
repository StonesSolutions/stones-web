# Sonido del reel «Pregúntale a tu Odoo»: voz + tema musical de STONES (agachado bajo la voz) + efectos discretos.
# Efectos sintetizados con las funciones de claude-animation-skills (Artem Novitckii, MIT).
import numpy as np, soundfile as sf
from scipy import signal
SR = 44100
OFF = 0.35
DUR = 22.5
N = int(DUR * SR)
rng = np.random.default_rng(7)
def T(n): return np.arange(n) / SR
def place(buf, x, at, g=1.0):
    i = int(at * SR); j = min(len(buf), i + len(x))
    if i < 0 or i >= len(buf): return
    buf[i:j] += x[:j - i] * g
def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi / (SR / 2), .99)], 'band'); return signal.lfilter(b, a, x)
def lp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'low'); return signal.lfilter(b, a, x)
def hp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'high'); return signal.lfilter(b, a, x)
def whoosh(dur=.35):
    n = int(dur * SR); x = rng.standard_normal(n); t = T(n)
    lo, hi = bp(x, 250, 1200), bp(x, 1500, 6000); k = np.linspace(0, 1, n)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return (lo * (1 - k) + hi * k) * e * 1.6
def chime(f=1760, dur=.8):
    n = int(dur * SR); t = T(n)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.01 * t) + .3 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 6) * np.minimum(1, t / .003) * .5
def sparkle():
    out = np.zeros(int(.7 * SR))
    for i, f in enumerate([2093, 2637, 3136, 4186]): place(out, chime(f, .5) * .5, i * .05)
    return out
def tick():
    n = int(.04 * SR); t = T(n); return hp(rng.standard_normal(n), 3000) * np.exp(-t * 200) * .8 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 150) * .4
def pop(f=600):
    n = int(.12 * SR); t = T(n); fr = f * (1 + 2 * t * 10); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 40)

sfx = np.zeros(N)
V = lambda v: v + OFF
place(sfx, sparkle(), V(3.08), .20)                                   # la idea
for k in range(16):                                                    # teclas al escribir la pregunta
    place(sfx, tick(), V(5.60 + k * 0.122 + rng.uniform(-.018, .018)), .16 + rng.uniform(0, .05))
place(sfx, pop(760), V(7.70), .22)                                     # enviar
place(sfx, whoosh(.3), V(10.72), .14)
for at, f in [(10.90, 520), (11.12, 620), (13.44, 700)]: place(sfx, pop(f), V(at), .34)   # salen las tarjetas
for at in [12.16, 12.72]: place(sfx, chime(1318, .35), V(at), .07)
place(sfx, whoosh(.3), V(15.62), .10)
place(sfx, chime(1568, .9), V(17.62), .16)                             # logo en pantalla
place(sfx, chime(1175, 1.4), V(19.46), .14); place(sfx, chime(1760, 1.4), V(19.52), .10)   # cierre

# musica: los primeros 22.5 s del tema de STONES
mus, msr = sf.read('/home/claude/brand/musica/tema_stones_60s.wav')
assert msr == SR, msr
mus = mus[:N]
if mus.ndim == 1: mus = np.stack([mus, mus], 1)

# voz
vo, vsr = sf.read('audio/vo.wav')
if vo.ndim > 1: vo = vo.mean(1)
vo = signal.resample_poly(vo, SR, vsr)
vo = hp(vo, 90)
envv = lp(np.abs(signal.hilbert(vo)), 20)
vo = vo * np.where(envv > .15, (.15 / np.maximum(envv, 1e-6)) ** .4, 1.0)
vo = vo / np.max(np.abs(vo)) * .9
VO = np.zeros(N); i0 = int(OFF * SR); VO[i0:i0 + len(vo)] = vo[:N - i0]
# la musica se agacha bajo la voz y sube en la tarjeta de cierre
venv = lp(np.abs(VO), 5); pres = np.clip(venv / .04, 0, 1); pres = lp(pres, 3)
t = T(N)
cierre = np.clip((t - (19.4 + OFF)) / .6, 0, 1)
gm = (.44 * (1 - .52 * pres)) * (1 - cierre) + .80 * cierre
entrada = np.clip(t / .25, 0, 1)
out = np.stack([VO + sfx * .8, VO + sfx * .8], 1) + mus * (gm * entrada)[:, None]
fade = np.ones(N); fl = int(1.5 * SR); fade[-fl:] = np.linspace(1, 0, fl) ** 1.3; out *= fade[:, None]
pk = np.max(np.abs(out)); out = out / pk * .89
sf.write('audio/mix.wav', out, SR)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print('mezcla', out.shape, 'rms %.1f dB' % rms(out), '| voz rms %.1f' % rms(VO[i0:i0 + len(vo)]), '| musica bajo voz %.1f, en cierre %.1f' % (rms((mus * gm[:, None])[int(5 * SR):int(15 * SR)] / pk * .89), rms((mus * gm[:, None])[int(20.3 * SR):int(21 * SR)] / pk * .89)))
