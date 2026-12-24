"""Base musical original de STONES (sintetizada por código, sin muestras ni material de terceros).
80 BPM, re mayor, 20 compases = 60 s. Cada 2 compases (6 s) coincide con una lámina del recap."""
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100
BPM = 80.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
NB = 20
T = NB * BAR
N = int(round(T * SR))
rng = np.random.default_rng(2026)

def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)

def tt(d):
    return np.arange(int(d * SR)) / SR

class Bus:
    def __init__(self):
        self.a = np.zeros((N + SR * 4, 2))
    def add(self, t0, sig, g=1.0, pan=0.0):
        i = int(round(t0 * SR))
        if i < 0:
            sig = sig[-i:]; i = 0
        n = min(len(sig), len(self.a) - i)
        if n <= 0:
            return
        if sig.ndim == 1:
            l = g * np.cos((pan + 1) * np.pi / 4) * 1.4142
            r = g * np.sin((pan + 1) * np.pi / 4) * 1.4142
            self.a[i:i + n, 0] += sig[:n] * l
            self.a[i:i + n, 1] += sig[:n] * r
        else:
            self.a[i:i + n] += sig[:n] * g

def ep(f, dur, vel=1.0):
    t = tt(dur + 1.6)
    idx = (2.3 * vel) * np.exp(-t / 0.25) + 0.3
    body = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    ratio = max(3, min(14, int(5200 / f)))
    tine = 0.32 * np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t / 0.05) * np.sin(2 * np.pi * f * ratio * t)) * np.exp(-t / 0.11)
    env = np.minimum(t / 0.004, 1) * np.exp(-t / 0.8)
    rel = np.where(t > dur, np.exp(-(t - dur) / 0.2), 1.0)
    return (body + tine) * env * rel * vel

def pad(f, dur):
    t = tt(dur + 1.4)
    out = np.zeros((len(t), 2))
    for ch, det in ((0, -7.0), (1, 7.0)):
        s = np.zeros(len(t))
        for dd, ph in ((det, 0.0), (-det * 0.45, 1.3)):
            ff = f * 2 ** (dd / 1200.0)
            for h in range(1, 7):
                s += np.sin(2 * np.pi * ff * h * t + ph * h) / h ** 1.9
        out[:, ch] = s
    env = np.minimum(t / 0.7, 1) ** 1.5 * np.where(t > dur, np.exp(-(t - dur) / 0.55), 1.0)
    trem = 0.9 + 0.1 * np.sin(2 * np.pi * 0.21 * t + f)
    return out * (env * trem)[:, None]

def bell(f, dur, vel=1.0):
    t = tt(dur + 2.2)
    y = np.sin(2 * np.pi * f * t + 1.3 * np.exp(-t / 0.28) * np.sin(2 * np.pi * 2 * f * t))
    y += 0.34 * np.sin(2 * np.pi * 3.0 * f * t) * np.exp(-t / 0.14)
    y += 0.12 * np.sin(2 * np.pi * 5.02 * f * t) * np.exp(-t / 0.06)
    env = np.minimum(t / 0.003, 1) * np.exp(-t / 0.95)
    return y * env * vel

def bass(f, dur):
    t = tt(dur + 0.12)
    y = 0.7 * np.sin(2 * np.pi * f * t) + 0.75 * np.sin(2 * np.pi * 2 * f * t) + 0.4 * np.sin(2 * np.pi * 3 * f * t) + 0.15 * np.sin(2 * np.pi * 4 * f * t)
    env = np.minimum(t / 0.008, 1) * (0.72 + 0.28 * np.exp(-t / 0.18)) * np.where(t > dur, np.exp(-(t - dur) / 0.05), 1.0)
    return np.tanh(y * env * 1.2) / 1.2

def kick():
    t = tt(0.5)
    f = 47 + 115 * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / 0.17)
    y += 0.45 * rng.standard_normal(len(t)) * np.exp(-t / 0.003)
    return y

SOS_SN = butter(2, [1300, 4200], btype='band', fs=SR, output='sos')
SOS_SH = butter(2, 6500, btype='high', fs=SR, output='sos')
SOS_RI = butter(2, [700, 6000], btype='band', fs=SR, output='sos')

def snap():
    t = tt(0.3)
    nz = sosfilt(SOS_SN, rng.standard_normal(len(t)))
    return nz * np.exp(-t / 0.05) + 0.3 * np.sin(2 * np.pi * 1850 * t) * np.exp(-t / 0.012)

def shaker(v):
    t = tt(0.12)
    return sosfilt(SOS_SH, rng.standard_normal(len(t))) * np.minimum(t / 0.004, 1) * np.exp(-t / 0.028) * v

def riser(d):
    t = tt(d)
    nz = sosfilt(SOS_RI, rng.standard_normal(len(t)))
    return nz * (t / d) ** 2.4

# ---- armonía: compases 0..19 ----
CH = {'D': dict(b=38, p=[50, 54, 61, 64], a=[62, 66, 69, 73, 76]),
      'Bm': dict(b=35, p=[47, 54, 57, 62], a=[59, 62, 66, 69, 74]),
      'G': dict(b=31, p=[43, 50, 54, 59], a=[59, 62, 66, 67, 74]),
      'A': dict(b=33, p=[45, 52, 61, 64], a=[57, 61, 64, 69, 73]),
      'Asus': dict(b=33, p=[45, 52, 62, 64], a=[57, 62, 64, 69, 74])}
PROG = (['D', 'Bm', 'G', 'A'] * 4) + ['D', 'Bm', 'G', 'D']

b_pad, b_ep, b_bass, b_kick, b_snap, b_sh, b_mel, b_fx = (Bus() for _ in range(8))
ARP = [0, 2, 3, 2, 4, 3, 2, 3]
VEL = [1.0, 0.55, 0.8, 0.55, 0.9, 0.55, 0.75, 0.6]
for bar, name in enumerate(PROG):
    t0 = bar * BAR
    c = CH[name]
    if name == 'A':
        s = CH['Asus']
        for m in s['p']:
            b_pad.add(t0, pad(hz(m), BAR / 2), 1.0)
        for m in c['p']:
            b_pad.add(t0 + BAR / 2, pad(hz(m), BAR / 2), 1.0)
    elif bar == 18:
        for m in CH['G']['p']:
            b_pad.add(t0, pad(hz(m), BAR / 2), 1.0)
        for m in CH['A']['p']:
            b_pad.add(t0 + BAR / 2, pad(hz(m), BAR / 2), 1.0)
    else:
        for m in c['p']:
            b_pad.add(t0, pad(hz(m), BAR * (1.6 if bar == 19 else 1.0)), 1.0)
    # arpegio
    sparse = bar < 4 or bar >= 18
    for k in range(8):
        if sparse and k not in (0, 3, 6):
            continue
        ch = c
        if name == 'A' and k < 4:
            ch = CH['Asus']
        if bar == 18:
            ch = CH['G'] if k < 4 else CH['A']
        m = ch['a'][ARP[k]]
        if bar == 19 and k > 3:
            continue
        sw = 0.018 if k % 2 else 0.0
        b_ep.add(t0 + k * BEAT / 2 + sw, ep(hz(m), BEAT * 0.9, VEL[k] * (0.8 if sparse else 1.0)), 1.0, pan=-0.25 + 0.12 * (k % 3))
    # bajo
    if 4 <= bar <= 18:
        root = c['b'] if bar != 18 else 31
        b_bass.add(t0, bass(hz(root), BEAT * 1.45))
        b_bass.add(t0 + BEAT * 1.5, bass(hz(root + 12), BEAT * 0.42), 0.7)
        r2 = root if bar != 18 else 33
        b_bass.add(t0 + BEAT * 2, bass(hz(r2), BEAT * 1.45))
        if bar % 2 == 1 and bar != 18:
            b_bass.add(t0 + BEAT * 3.5, bass(hz(root + 7), BEAT * 0.42), 0.65)
    if bar == 19:
        b_bass.add(t0, bass(hz(38), BEAT * 3.2))
    # batería
    if 4 <= bar <= 17:
        b_kick.add(t0, kick())
        b_kick.add(t0 + 2 * BEAT, kick(), 0.92)
        if bar % 2 == 1:
            b_kick.add(t0 + 3.5 * BEAT, kick(), 0.55)
        acc = [1.0, 0.35, 0.65, 0.35]
        for s16 in range(16):
            sw = 0.014 if s16 % 2 else 0.0
            b_sh.add(t0 + s16 * BEAT / 4 + sw, shaker(acc[s16 % 4]), 1.0, pan=0.35)
    if bar == 18:
        b_kick.add(t0, kick(), 0.9)
    if 8 <= bar <= 17:
        b_snap.add(t0 + 1 * BEAT, snap(), 1.0)
        b_snap.add(t0 + 3 * BEAT, snap(), 0.9)

# melodía (compases 8 a 15): frases de 2 compases
FA = [(78, 0, 1.5), (81, 1.5, 0.5), (83, 2, 2), (81, 4, 1.5), (78, 5.5, 0.5), (74, 6, 2)]
FB = [(83, 0, 1.5), (81, 1.5, 0.5), (79, 2, 2), (76, 4, 1.5), (78, 5.5, 0.5), (81, 6, 2)]
FB2 = [(83, 0, 1.5), (81, 1.5, 0.5), (79, 2, 2), (76, 4, 1.5), (81, 5.5, 0.5), (86, 6, 2)]
for i, fr in enumerate([FA, FB, FA, FB2]):
    t0 = (8 + 2 * i) * BAR
    for m, b0, d in fr:
        b_mel.add(t0 + b0 * BEAT, bell(hz(m), d * BEAT, 0.9), 1.0, pan=0.22)
# entradas suaves antes de los compases 4 y 8, y cierre
b_fx.add(4 * BAR - 1.4, riser(1.4), 0.5)
b_fx.add(8 * BAR - 1.4, riser(1.4), 0.6)
b_fx.add(16 * BAR - 1.2, riser(1.2), 0.4)

# ---- efectos y mezcla ----
def ir(d, tau, lp):
    t = tt(d)
    sos = butter(1, lp, btype='low', fs=SR, output='sos')
    o = np.stack([sosfilt(sos, rng.standard_normal(len(t))) for _ in range(2)], axis=1)
    o *= (np.exp(-t / tau) * np.minimum(t / 0.012, 1))[:, None]
    return o / np.sqrt((o ** 2).sum(axis=0)).max()

IR = ir(2.4, 0.55, 5200)

def rev(x):
    o = np.zeros_like(x)
    for ch in range(2):
        o[:, ch] = fftconvolve(x[:, ch], IR[:, ch])[:len(x)]
    return o

def delay(x, d=BEAT * 0.75, fb=0.36, taps=5):
    o = np.zeros_like(x)
    n = int(d * SR)
    g = 1.0
    for k in range(1, taps + 1):
        g *= fb
        sh = np.zeros_like(x)
        sh[k * n:] = x[:-k * n]
        if k % 2:
            sh = sh[:, ::-1] * np.array([1.0, 0.55])
        else:
            sh = sh * np.array([0.55, 1.0])
        o += sh * g
    return o

# envolvente del bombo para un bombeo leve del colchón
kenv = np.abs(b_kick.a).max(axis=1)
sos_env = butter(1, 9, btype='low', fs=SR, output='sos')
kenv = np.clip(sosfilt(sos_env, kenv) * 3.0, 0, 1)
duck = (1 - 0.22 * kenv)[:, None]

pad_m = b_pad.a * 0.066 * duck
ep_d = b_ep.a * 0.30
ep_m = (ep_d + delay(ep_d) * 0.6) * duck
mel_d = b_mel.a * 0.20
mel_m = mel_d + delay(mel_d, fb=0.3, taps=3) * 0.5
bass_m = b_bass.a * 0.25
kick_m = b_kick.a * 0.50
snap_m = b_snap.a * 0.30
sh_m = b_sh.a * 0.13
fx_m = b_fx.a * 0.05
wet = rev(pad_m * 0.55 + ep_m * 0.32 + mel_m * 0.5 + snap_m * 0.8 + fx_m * 0.6 + sh_m * 0.2)
mix = pad_m + ep_m + mel_m * 1.12 + bass_m + kick_m + snap_m + sh_m + fx_m + wet * 0.30
mix = mix[:N]
mix = sosfilt(butter(2, 28, btype='high', fs=SR, output='sos'), mix, axis=0)
mix = mix - 0.38 * sosfilt(butter(1, 95, btype='low', fs=SR, output='sos'), mix, axis=0)
mix = mix + 0.85 * sosfilt(butter(1, 2800, btype='high', fs=SR, output='sos'), mix, axis=0)
# entrada y salida
fi = int(0.35 * SR); fo = int(1.6 * SR)
mix[:fi] *= (np.arange(fi) / fi)[:, None] ** 1.5
mix[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]
pk = np.abs(mix).max()
mix = np.tanh(mix / pk * 1.15) / np.tanh(1.15)
mix *= 0.84 / np.abs(mix).max()
out = sys.argv[1] if len(sys.argv) > 1 else 'tema_stones_60s.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
print('ok', out, 'dur %.2f s' % (len(mix) / SR), 'pico %.3f' % np.abs(mix).max(), 'rms %.1f dB' % rms(mix))
for nm, b in (('colchon', pad_m), ('piano', ep_m), ('melodia', mel_m), ('bajo', bass_m), ('bombo', kick_m), ('chasquido', snap_m), ('shaker', sh_m), ('reverb', wet * 0.30)):
    seg = b[int(30 * SR):int(42 * SR)]
    print('  %-10s rms %.1f dB  pico %.3f' % (nm, rms(seg), np.abs(seg).max()))
