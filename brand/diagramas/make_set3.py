"""Figuras de cuerpo para los articulos diarios de PUNTA DE LANZA (2400x1350).

Reutiliza los diagramas por seccion de las portadas v4 (brand/portadas_v4), sin
titulares: el pie de foto lo pone cada articulo. Solo llevan la cabecera
PUNTA de LANZA y la firma STONES BUSINESS GROUP.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'sbs_logo'))
import pdl_logo as PDL  # noqa: E402

# Carga solo las definiciones del generador de portadas (sin volver a dibujarlas).
_src = open(os.path.join(HERE, '..', 'portadas_v4', 'make_portadas_v4.py'), encoding='utf-8').read()
_src = _src.split('\nfor c in CATS:')[0]
NS = {'__file__': os.path.join(HERE, '..', 'portadas_v4', 'make_portadas_v4.py'), '__name__': 'portadas_defs'}
exec(compile(_src, 'make_portadas_v4.py', 'exec'), NS)
TH = NS['TH']

W, H = 2400, 1350
R0 = 208.0          # radio con el que se dibujaron los diagramas en la portada horizontal
SCALE = 2.5           # se escalan como grupo para conservar grosores proporcionales

FIGS = [
    ('fig10_interruptores', 'd_tip', 'ivory'),
    ('fig11_antes_despues', 'd_caso', 'jade'),
    ('fig12_calendario', 'd_fiscal', 'ink'),
    ('fig13_arbol', 'd_preg', 'ivory'),
    ('fig14_escalera', 'd_sbs', 'ink'),
    ('fig15_cien_puntos', 'd_dato', 'jade'),
    ('fig16_ruta', 'd_consejo', 'ink'),
    ('fig17_medidor', 'd_tips', 'ivory'),
]


def figura(name, fn, theme):
    T = TH[theme]
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Montserrat, Poppins, sans-serif">' % (W, H, W, H),
         '<defs>%s</defs>' % T['bgdef']]
    for b in T['bg']:
        p.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, b))
    p.append(PDL.linea_izq(140, 150, 23, T['logo'], T['logo2'])[0])
    p.append('<g transform="translate(%d,%d) scale(%.3f)">' % (W // 2, 700, SCALE))
    p += NS[fn](0, 0, R0, T)
    p.append('</g>')
    p.append('<text x="2260" y="1262" text-anchor="end" font-size="17" font-weight="500" letter-spacing="6" fill="%s">STONES BUSINESS GROUP</text>' % T['sub'])
    p.append('</svg>')
    svg = os.path.join(HERE, name + '.svg')
    with open(svg, 'w', encoding='utf-8') as f:
        f.write('\n'.join(p))
    subprocess.run(['rsvg-convert', '-w', '2400', svg, '-o', os.path.join(HERE, name + '.png')], check=True)
    subprocess.run(['rsvg-convert', '-w', '900', svg, '-o', os.path.join(HERE, '_prev_' + name + '.png')], check=True)


if __name__ == '__main__':
    for f in FIGS:
        figura(*f)
    print('ok', [f[0] for f in FIGS])
