# -*- coding: utf-8 -*-
"""Capturas para la edición del 30 dic 2026 de PUNTA DE LANZA («Cierre de año en Odoo: orden fiscal antes de cerrar», blog.post 27).
Origen: base de demostración pública de Odoo (demo5.odoo.com, Enterprise, español de México), con sus datos de ejemplo.
En «Fechas de bloqueo» se escribió 31/12/2026 solo para la captura y se descartó sin guardar. Sin datos de STONES ni de clientes.
Reutiliza las funciones de brand/hoy_1228/capturas/anotar.py.
Uso: python3 anotar.py  ->  out/fig1..fig3.png  y  la hoja para revisar"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/claude/brand/hoy_1228/capturas')
import anotar as base
base.SRC, base.OUT = os.path.join(D, 'src'), os.path.join(D, 'out')

FIGS = [
    ('fig1-tablero-de-contabilidad', 's1_tablero.jpg', (0, 44, 1374, 520),
     [((254, 252, 444, 313), '1', (240, 262)), ((708, 252, 897, 332), '2', (694, 262)),
      ((1056, 254, 1172, 288), '3', (1186, 271))], False, None, [],
     'Lo pendiente, en una sola pantalla',
     '1: facturas de clientes por validar, sin pagar y atrasadas. 2: lo mismo con las de proveedores. 3: movimientos del banco que faltan por conciliar.'),
    ('fig2-conciliacion-bancaria', 's2_conciliacion.jpg', (0, 44, 1389, 798),
     [((838, 227, 1052, 256), '1', (822, 241)), ((838, 416, 966, 476), '2', (822, 446)),
      ((1286, 111, 1386, 141), '3', (1270, 126))], False, None, [],
     'El banco contra la contabilidad, movimiento por movimiento',
     '1: Odoo propone la factura que corresponde al movimiento; se confirma con «Conciliar». 2: lo que no reconoce pide contacto y cuenta: ahí están las diferencias por investigar. 3: el saldo del banco según la contabilidad.'),
    ('fig3-fechas-de-bloqueo', 's3_bloqueo.jpg', (222, 208, 1167, 660),
     [((238, 276, 1150, 312), '1', (1140, 276)), ((232, 466, 616, 497), '2', (634, 481)),
      ((238, 507, 843, 565), '3', (843, 507))], False, None, [],
     'Bloquear el periodo, cuando ya esté revisado',
     '1: Odoo avisa si todavía hay asientos en borrador en el periodo que se quiere bloquear. 2: «Bloquear todo» cierra hasta esa fecha y admite excepciones. 3: el bloqueo permanente es irreversible.'),
]
ims = []
for n, src, crop, marcas, velo, lupa, aros, tit, pie in FIGS:
    ims.append((base.figura(n, src, crop, marcas, velo, lupa, aros), tit, pie))
    print(n, ims[-1][0].size, os.path.getsize(os.path.join(base.OUT, n + '.png')) // 1024, 'KB')
W = 1240; M = 50
FT = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf', 30)
FP = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf', 23)
FH = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf', 22)
def partir(t, f, ancho):
    ls, l = [], ''
    for w in t.split():
        if f.getlength((l + ' ' + w).strip()) <= ancho: l = (l + ' ' + w).strip()
        else: ls.append(l); l = w
    return ls + [l]
bloques, alto = [], 150
for im, tit, pie in ims:
    k = min(1.0, (W - 2 * M) / im.width)
    im2 = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS) if k < 1 else im
    lp = partir(pie, FP, W - 2 * M)
    bloques.append((im2, tit, lp)); alto += im2.height + 62 + 34 * len(lp) + 70
hoja = Image.new('RGB', (W, alto), (255, 255, 255)); d = ImageDraw.Draw(hoja)
d.text((M, 44), 'PUNTA DE LANZA · CAPTURAS PARA «CIERRE DE AÑO EN ODOO»', font=FH, fill=(20, 20, 20))
d.text((M, 80), 'Odoo Enterprise en línea, base de demostración con datos de ejemplo. Por autorizar.', font=FP, fill=(110, 110, 106))
d.line((M, 124, W - M, 124), fill=(20, 20, 20), width=2)
y = 150
for im2, tit, lp in bloques:
    hoja.paste(im2, (M, y)); y += im2.height + 18
    d.text((M, y), tit, font=FT, fill=(17, 17, 17)); y += 44
    for l in lp:
        d.text((M, y), l, font=FP, fill=(85, 85, 82)); y += 34
    y += 70
p = os.path.join(D, 'Capturas - Cierre de año en Odoo.jpg')
hoja.save(p, quality=90); print(p, hoja.size)
