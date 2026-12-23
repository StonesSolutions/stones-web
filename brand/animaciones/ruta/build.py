#!/usr/bin/env python3
"""RUTA: ficha.json -> una ciudad 3D clara donde la ruta se dibuja, cae el pin y la camara se abre (1080x1920, 4 s).
Identidad Stones / PUNTA DE LANZA. Adaptado de /map-route (claude-animation-skills, MIT); la plantilla sale de adaptar.py.

    python3 ruta/build.py <ficha.json> [--snap 1.0,3.8]

Ficha: destination, minutes, distance, unit, places (5 rotulos decorativos), accent, seed, llegada, seccion, firma, url, hold, out.
El mapa es decorativo, no geografia real: si los tiempos o distancias no son de un caso real, la pieza lo dice ("url": "Ejemplo ilustrativo").
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import stones_anim  # noqa: E402

DEFAULTS = {'destination': None, 'minutes': None, 'distance': None, 'unit': 'km',
            'places': ['Zona industrial', 'Parque Norte', 'Mercado', 'Alameda', 'Río'],
            'accent': '#036D4C', 'seed': 7, 'llegada': 'Llegaste'}


def check(spec):
    if not spec['destination'] or spec['minutes'] is None or spec['distance'] is None:
        sys.exit('ficha: "destination", "minutes" y "distance" son obligatorios')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', spec['accent']):
        sys.exit('ficha: "accent" debe ser un color hex como "#036D4C"')
    if len(spec['destination']) > 26:
        print('nota: un destino de mas de ~26 caracteres hace una tarjeta ancha')
    spec['places'] = (list(spec['places']) + [''] * 5)[:5]


if __name__ == '__main__':
    stones_anim.build(HERE / 'template.html', DEFAULTS, duration=lambda s: 4.0, three=True, check=check)
