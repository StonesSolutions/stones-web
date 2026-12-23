#!/usr/bin/env python3
"""CAPAS: ficha.json -> un bloque de seis placas 3D que se separa capa por capa, cada una con su rotulo (1080x1920, 4.2 s).
Identidad Stones / PUNTA DE LANZA. Reescrito a partir de /breakdown (claude-animation-skills, MIT).

    python3 capas/build.py <ficha.json> [--snap 1.0,3.9]

Ficha: title, subtitle, labels (6 pares ["Nombre", "nota corta"], de arriba hacia abajo; la sexta es la base),
       accent, seccion, firma, url, hold, out.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import stones_anim  # noqa: E402

DEFAULTS = {
    'title': 'Odoo,', 'subtitle': 'capa por capa',
    'labels': [['Ventas', 'cotiza, vende y cobra'], ['Inventario', 'existencias al día'], ['Compras', 'pide lo que falta'],
               ['Fabricación', 'órdenes y costos'], ['Contabilidad', 'CFDI 4.0 y cierre'], ['Una sola base', 'todo sale de aquí']],
    'accent': '#D5B84F',
}


def check(spec):
    lb = spec['labels']
    if not isinstance(lb, list) or len(lb) != 6 or not all(isinstance(x, list) and 1 <= len(x) <= 2 for x in lb):
        sys.exit('ficha: "labels" lleva 6 entradas, de arriba hacia abajo, cada una ["Nombre", "nota corta"] (["", ""] oculta una)')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', spec['accent']):
        sys.exit('ficha: "accent" debe ser un color hex como "#D5B84F"')
    for name, *note in lb:
        if len(name) > 16 or (note and len(note[0]) > 24):
            print(f'nota: "{name}" es largo para la columna de rotulos (nombres ~16, notas ~24 caracteres)')


if __name__ == '__main__':
    stones_anim.build(HERE / 'template.html', DEFAULTS, duration=lambda s: 4.2, three=True, check=check)
