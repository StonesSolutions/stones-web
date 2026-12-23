#!/usr/bin/env python3
"""Voz en off en espanol con Kokoro (gratis, local). Se corre desde la carpeta del reel con el Python de kit/.venv:
lee script.json (lista de frases) y escribe audio/vo_kokoro.wav y audio/lines.json.

    voz_es.py [voz] [velocidad] [idioma]      por defecto: em_alex 1.0 es   (otras voces en espanol: ef_dora, em_santa)

pronuncia.json (opcional, junto al guion) cambia como se DICE una palabra sin tocar como se ESCRIBE en los subtitulos:
    {"Odoo": "Odú", "STEP BY STEP": "estep bai estep", "CFDI": "ce efe de i"}
Adaptado de tts_kokoro.py de claude-animation-skills (Artem Novitckii, MIT), que fijaba lang="en-us".
"""
import json, os, re, shutil, sys, tempfile
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro, EspeakConfig
import espeakng_loader

KIT = os.environ.get('ANIM_KIT', '/home/claude/ext/claude-animation-skills/kit')
data = espeakng_loader.get_data_path()
if len(data) > 100:                                   # espeak-ng falla con rutas largas: usa una copia en una ruta corta
    short = os.path.join(tempfile.gettempdir(), 'kokoro-espeak-ng-data')
    if not os.path.exists(os.path.join(short, 'phontab')):
        shutil.rmtree(short, ignore_errors=True); shutil.copytree(data, short)
    data = short
espeak = EspeakConfig(lib_path=espeakng_loader.get_library_path(), data_path=data)

voice = sys.argv[1] if len(sys.argv) > 1 else 'em_alex'
speed = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
lang = sys.argv[3] if len(sys.argv) > 3 else 'es'
k = Kokoro(os.path.join(KIT, 'models/kokoro-v1.0.onnx'), os.path.join(KIT, 'models/voices-v1.0.bin'), espeak_config=espeak)
os.makedirs('audio', exist_ok=True)
lines = json.load(open('script.json', encoding='utf-8'))
DICE = json.load(open('pronuncia.json', encoding='utf-8')) if os.path.exists('pronuncia.json') else {}
GAP = 0.14
out, t, meta = [], 0.0, []
for i, line in enumerate(lines):
    dicho = line
    for a, b in DICE.items():
        dicho = re.sub(re.escape(a), b, dicho)
    samples, sr = k.create(dicho, voice=voice, speed=speed, lang=lang)
    a = np.abs(samples); idx = np.where(a > 0.01)[0]
    samples = samples[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.05 * sr)]
    sf.write(f'audio/line_{i:02d}.wav', samples, sr)
    meta.append({'i': i, 'text': line, 'start': round(t, 3), 'dur': round(len(samples) / sr, 3)})
    out.append(samples)
    gap = GAP + (0.14 if i == 0 or line.rstrip().endswith(('?', '!')) else 0)
    out.append(np.zeros(int(gap * sr), dtype=samples.dtype))
    t += len(samples) / sr + gap
vo = np.concatenate(out)
sf.write('audio/vo_kokoro.wav', vo, sr)
json.dump(meta, open('audio/lines.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(f'{voice} ({lang}) total {len(vo) / sr:.2f}s')
for m in meta:
    print(m)
