#!/usr/bin/env python3
"""PASOS: ficha.json -> escalones de linea fina, un punto dorado los sube y remata la frase (1080x1920).
Identidad Stones / PUNTA DE LANZA. Adaptado de /minimalistic-graphics (claude-animation-skills, MIT).

    python3 pasos/build.py <ficha.json> [--snap 2.2,4.6]

Ficha: lines (1 o 2 frases; *asteriscos* resaltan en cursiva dorada), steps (3 a 7), meta (rotulo junto a la orbita),
       seccion, tema (jade | negro | marfil), firma, url, hold, out.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import stones_anim  # noqa: E402

DEFAULTS = {'lines': ['Una fase a la vez.', 'Así se implementa *STEP BY STEP*.'], 'steps': 5, 'meta': ''}


def payoff(spec):
    """cuando el punto llega arriba; la plantilla usa la misma formula"""
    n = spec['steps']
    step = min(.5, max(.3, 1.6 / (n - 1)))
    return .42 + step * (n - 2) + .58


def check(spec):
    if not isinstance(spec['steps'], int) or not 3 <= spec['steps'] <= 7:
        sys.exit('ficha: "steps" debe ser un entero de 3 a 7')
    if not isinstance(spec['lines'], list) or not 1 <= len(spec['lines']) <= 2:
        sys.exit('ficha: "lines" lleva 1 o 2 frases cortas')
    for l in spec['lines']:
        if len(l.replace('*', '')) > 32:
            print(f'nota: "{l}" es larga; puede salirse del margen (hasta ~32 caracteres)')
        if 'step by step' in l.lower() and 'STEP BY STEP' not in l:
            sys.exit('ficha: la metodologia se escribe siempre "STEP BY STEP", en mayusculas')


if __name__ == '__main__':
    stones_anim.build(HERE / 'template.html', DEFAULTS, duration=lambda s: payoff(s) + 1.6, check=check)
