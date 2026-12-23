#!/usr/bin/env python3
"""Animaciones verticales (1080x1920) con la identidad de Stones Business Group y PUNTA DE LANZA.

Motor: claude-animation-skills de Artem Novitckii (MIT) -> kit/anim.py + HyperFrames + GSAP (+ three.js en las 3D).
Este modulo solo agrega los activos de marca (carpeta assets/ -> brand/ dentro del render) y el Chrome del sistema.

    build(plantilla, valores_por_defecto, duracion, three=False, check=None)
    uso de cada generador:  python3 <pieza>/build.py <ficha.json> [--snap 1.5,3.2]
"""
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
def _motor():
    if os.environ.get('ANIM_KIT'):
        return Path(os.environ['ANIM_KIT'])
    opciones = (HERE / 'motor' / 'claude-animation-skills' / 'kit', Path('/home/claude/ext/claude-animation-skills/kit'))
    return next((c for c in opciones if (c / 'anim.py').exists()), opciones[0])


KIT = _motor()
ASSETS = HERE / 'assets'
if not (KIT / 'anim.py').exists():
    sys.exit(f'no encuentro el motor en {KIT}: corre primero  bash instalar.sh  (o define ANIM_KIT)')
sys.path.insert(0, str(KIT))
import anim  # noqa: E402

for chrome in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
               '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'):
    if 'HYPERFRAMES_BROWSER_PATH' not in os.environ and os.path.exists(chrome):
        os.environ['HYPERFRAMES_BROWSER_PATH'] = chrome

MARCA = {'tema': 'jade', 'seccion': '', 'firma': 'STONES BUSINESS GROUP', 'url': 'www.stones.mx/blog'}
TEMAS = ('jade', 'negro', 'marfil')


def build(template, defaults, duration=lambda spec: 4.0, three=False, check=None):
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        sys.exit(f'uso: {Path(sys.argv[0]).name} <ficha.json> [--snap 1.5,3.2]')
    spec_path = Path(args[0]).resolve()
    snap = None
    if '--snap' in args:
        snap = [float(x) for x in args[args.index('--snap') + 1].split(',')]
    anim.check_setup(three)
    spec = anim.load_spec(spec_path, {**MARCA, **defaults})
    if spec['tema'] not in TEMAS:
        sys.exit(f'ficha: "tema" debe ser uno de {TEMAS}')
    if check:
        check(spec)
    dur = duration(spec) + float(spec.get('hold', 0))
    out = Path(spec['out']) if spec.get('out') else spec_path.with_suffix('.mp4')
    if not out.is_absolute():
        out = spec_path.parent / out
    if spec.get('template'):
        template = (spec_path.parent / spec['template']).resolve()
    work = spec_path.parent / '.work' / out.stem
    anim.prepare(template, spec, dur, work, three)
    for f in ASSETS.iterdir():                      # logotipos y tipografia de marca -> brand/
        anim.link(f, work / 'brand' / f.name)
    if snap:
        anim.snapshots(work, snap, out.with_suffix('.snaps'))
        return
    anim.render(work, out)
    sh = out.with_suffix('.sheet.jpg')
    anim.sheet(out, sh)
    print(f'listo: {out}\nhoja: {sh}')
