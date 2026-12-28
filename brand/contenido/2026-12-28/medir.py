# -*- coding: utf-8 -*-
"""Mide una toma de voz: pausas (tramos por debajo de -40 dB) y tramos hablados. Uso: medir.py toma.wav [umbral_dB] [min_pausa_s]"""
import sys, soundfile as sf, numpy as np
x, sr = sf.read(sys.argv[1]); thr = float(sys.argv[2]) if len(sys.argv) > 2 else -40; mind = float(sys.argv[3]) if len(sys.argv) > 3 else 0.06
h, w = int(sr * 0.01), int(sr * 0.03); n = (len(x) - w) // h
db = 20 * np.log10(np.array([np.sqrt(np.mean(x[i * h:i * h + w] ** 2)) for i in range(n)]) + 1e-9)
print('dur %.3f  pico %.3f  piso p5 %.0f dB' % (len(x) / sr, np.abs(x).max(), np.percentile(db, 5)))
low = db < thr; segs = []; i = 0
while i < n:
    if low[i]:
        j = i
        while j < n and low[j]: j += 1
        if (j - i) * 0.01 >= mind: segs.append((round(i * 0.01, 2), round(j * 0.01 + 0.02, 2)))
        i = j
    else: i += 1
print('pausas:', ' '.join('%.2f-%.2f(%.2f)' % (a, b, b - a) for a, b in segs))
ed = [0.0] + [v for s in segs for v in s] + [round(len(x) / sr, 2)]
hab = [(ed[k], ed[k + 1]) for k in range(1, len(ed) - 1, 2)] if segs and segs[0][0] == 0 else [(ed[k], ed[k + 1]) for k in range(0, len(ed) - 1, 2)]
print('hablado:', ' '.join('%.2f-%.2f(%.2f)' % (a, b, b - a) for a, b in hab if b - a > 0.02))
