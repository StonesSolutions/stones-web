#!/usr/bin/env python3
"""DATO: ficha.json -> una linea o escalera que se dibuja mientras un numero cuenta (1080x1920, 4.6 s).
Identidad Stones / PUNTA DE LANZA. Adaptado de /graph (claude-animation-skills, MIT).

    python3 dato/build.py <ficha.json> [--snap 1.5,4.4]

Ficha: label, values, labels, final, prefix, suffix, decimals, min, ticks, step, nota, fuente,
       seccion, tema (jade | negro | marfil), firma, url, hold, out.
Regla: solo datos reales y con fuente; si la curva es ilustrativa, se dice en "fuente".
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import stones_anim  # noqa: E402

DEFAULTS = {'label': '', 'values': None, 'labels': [], 'final': None, 'prefix': '', 'suffix': '', 'decimals': 0,
            'min': 0, 'ticks': None, 'step': False, 'nota': '', 'fuente': ''}


def check(spec):
    v = spec['values']
    if not isinstance(v, list) or len(v) < 2 or not all(isinstance(x, (int, float)) for x in v):
        sys.exit('ficha: "values" necesita 2 o mas numeros')
    if min(v) < spec['min'] or max(v) <= spec['min']:
        sys.exit('ficha: todos los valores deben ser mayores o iguales que "min" y al menos uno mayor')
    if len(spec['label']) > 34:
        print('nota: "label" largo; puede salirse del margen (hasta ~34 caracteres)')


if __name__ == '__main__':
    stones_anim.build(HERE / 'template.html', DEFAULTS, duration=lambda s: 4.6, check=check)
