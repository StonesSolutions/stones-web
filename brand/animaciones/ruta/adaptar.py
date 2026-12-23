#!/usr/bin/env python3
"""Genera ruta/template.html a partir de la plantilla original de /map-route (claude-animation-skills, MIT),
aplicando la identidad de Stones: Poppins, mapa en marfil y jade, ruta jade, pin dorado, textos en espanol,
cabecera de PUNTA DE LANZA y pie de Stones. Se vuelve a correr si el paquete original se actualiza.

    python3 ruta/adaptar.py [ruta/al/template.html original]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/home/claude/ext/claude-animation-skills/skills/map-route/template.html')
s = SRC.read_text(encoding='utf-8')

REP = [
    ('<html lang="en">', '<html lang="es">'),
    ("@font-face{font-family:'Inter';font-weight:500;src:url(fonts/inter-500-normal.woff2) format('woff2')}\n"
     "@font-face{font-family:'Inter';font-weight:600;src:url(fonts/inter-600-normal.woff2) format('woff2')}\n"
     "@font-face{font-family:'Inter';font-weight:700;src:url(fonts/inter-700-normal.woff2) format('woff2')}",
     "@font-face{font-family:'Poppins';font-weight:400;src:url(brand/Poppins-Regular.ttf) format('truetype')}\n"
     "@font-face{font-family:'Poppins';font-weight:500;src:url(brand/Poppins-Regular.ttf) format('truetype')}\n"
     "@font-face{font-family:'Poppins';font-weight:600;src:url(brand/Poppins-Medium.ttf) format('truetype')}\n"
     "@font-face{font-family:'Poppins';font-weight:700;src:url(brand/Poppins-Medium.ttf) format('truetype')}"),
    ("#eta{position:absolute;left:110px;top:250px;", "#eta{position:absolute;left:110px;top:340px;"),
    ("#eta span{display:block;margin-top:8px;font:500 25px/1 'Inter';color:#6b6f75}\n</style>",
     "#eta span{display:block;margin-top:8px;font:500 25px/1 'Inter';color:#6b6f75}\n"
     "#cab,#pie{position:absolute;left:110px;right:110px;background:rgba(255,255,255,.95);display:flex;align-items:center;justify-content:space-between;"
     "box-shadow:0 10px 30px rgba(30,40,60,.12)}\n"
     "#cab{top:236px;height:80px;border-radius:24px;padding:0 30px}\n"
     "#cab img{height:46px}\n"
     "#sec{font:600 19px/1 'Inter';letter-spacing:.28em;text-transform:uppercase;color:#036D4C;white-space:nowrap}\n"
     "#pie{top:1420px;height:60px;border-radius:20px;padding:0 30px;font:600 17px/1 'Inter';letter-spacing:.3em;color:#6b736e;white-space:nowrap}\n"
     "#pie em{font-style:normal;font-weight:500;letter-spacing:.12em}\n</style>"),
    ('<div id="card"><b id="cardn"></b>',
     '<div id="cab"><img src="brand/pdl_linea_jade.svg" alt=""><span id="sec"></span></div>\n'
     '<div id="pie"><span id="firma"></span><em id="url"></em></div>\n'
     '<div id="card"><b id="cardn"></b>'),
    ("document.getElementById('cardn').textContent = SPEC.destination;",
     "document.getElementById('cardn').textContent = SPEC.destination;\n"
     "document.getElementById('sec').textContent = SPEC.seccion || '';\n"
     "document.getElementById('firma').textContent = SPEC.firma || '';\n"
     "document.getElementById('url').textContent = SPEC.url || '';"),
    ("const BG = 0xeef0f1;", "const BG = 0xeef0ec;"),
    ("new THREE.MeshStandardMaterial({ color: 0xf7f7f5, roughness: 1 }));", "new THREE.MeshStandardMaterial({ color: 0xf6f5f1, roughness: 1 }));"),
    ("ribbonAlong(riverZ, RIVER_HW, 0.02, 0x9fcbf2);", "ribbonAlong(riverZ, RIVER_HW, 0.02, 0xb9d8cd);"),
    ("const parkMat = new THREE.MeshStandardMaterial({ color: 0xd3e9c6, roughness: 1 });", "const parkMat = new THREE.MeshStandardMaterial({ color: 0xcfe6da, roughness: 1 });"),
    ("tInst.setColorAt(i, col.set(rnd() < .5 ? 0x8fcd78 : 0x7cbf68));", "tInst.setColorAt(i, col.set(rnd() < .5 ? 0x2f9a74 : 0x1b7f5c));"),
    ("const pinMat = new THREE.MeshStandardMaterial({ color: 0xf0483e, roughness: .45, metalness: 0 });",
     "const pinMat = new THREE.MeshStandardMaterial({ color: 0xD5B84F, roughness: .42, metalness: 0 });"),
    ("const inside = sx > 140 && sx < 940 && sy > 400 && sy < 1560;", "const inside = sx > 140 && sx < 940 && sy > 500 && sy < 1380;"),
    ("etan.textContent = pr >= 1 ? 'Arrived' : `${Math.max(1, Math.round(MIN * (1 - pr)))} min`;",
     "etan.textContent = pr >= 1 ? (SPEC.llegada || 'Llegaste') : `${Math.max(1, Math.round(MIN * (1 - pr)))} min`;"),
    ("etad.textContent = pr >= 1 ? `${fmtD(KM)} in ${MIN} min` : `${fmtD(Math.max(.1, left))} to go`;",
     "etad.textContent = pr >= 1 ? `${fmtD(KM)} en ${MIN} min` : `faltan ${fmtD(Math.max(.1, left))}`;"),
]
for a, b in REP:
    if s.count(a) != 1:
        sys.exit(f'la plantilla original cambio; no encuentro una sola vez: {a[:70]!r} ({s.count(a)})')
    s = s.replace(a, b)
s = s.replace("'Inter'", "'Poppins'")
s = s.replace('<style>', '<!-- RUTA: adaptacion de /map-route de claude-animation-skills (Artem Novitckii, MIT) a la identidad de Stones. Generado por ruta/adaptar.py -->\n<style>', 1)
(HERE / 'template.html').write_text(s, encoding='utf-8')
print('escrito', HERE / 'template.html', len(s))
