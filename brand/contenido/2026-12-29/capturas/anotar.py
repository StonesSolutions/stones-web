# -*- coding: utf-8 -*-
"""Capturas para la edición del 29 dic 2026 de PUNTA DE LANZA («La distribuidora que dejó de vender a ciegas», blog.post 26).
Origen: base de demostración pública de Odoo (demo5.odoo.com, Enterprise, español de México) con una cotización de ejemplo
creada para esto (S00074, cliente «Mueblería La Central», lista de precios «Mayoristas»). Sin datos de STONES ni de clientes.
Reutiliza las funciones de brand/hoy_1228/capturas/anotar.py.
Uso: python3 anotar.py  ->  out/fig1..fig3.png  y  la hoja para revisar"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/claude/brand/hoy_1228/capturas')
import anotar as base
base.SRC, base.OUT = os.path.join(D, 'src'), os.path.join(D, 'out')

FIGS = [
    ('fig1-cotizacion-con-lista-de-precios', 's1_cotizacion.jpg', (0, 44, 872, 668),
     [((32, 219, 432, 249), '1', (432, 219)), ((443, 255, 722, 285), '2', (722, 255)),
      ((293, 457, 317, 481), '3', (305, 527)), ((293, 575, 317, 599), None, None)], False, None, [],
     'La cotización deja de salir «a ciegas»',
     '1: el cliente. 2: su lista de precios, que fija el precio de cada línea. 3: el ícono rojo avisa, antes de confirmar, que las existencias no alcanzan para esa cantidad.'),
    ('fig2-disponibilidad-en-la-linea', 's2_disponibilidad.jpg', (20, 248, 860, 622),
     [((151, 262, 459, 454), None, None), ((240, 456, 318, 482), None, None)], True, None, [],
     'Un clic en el ícono muestra la disponibilidad',
     'Existencias pronosticadas para la fecha de entrega y cuánto queda disponible, ya contando las operaciones planeadas. Desde ahí se abre el pronóstico completo.'),
    ('fig3-reporte-pronosticado', 's3_pronostico.jpg', (0, 104, 1389, 868),
     [((828, 110, 1374, 168), '1', (812, 139)), ((18, 742, 1358, 784), '2', (1358, 742))], False, None, [],
     'Un solo inventario, a la vista',
     '1: a la mano, más lo que viene en camino, menos lo ya comprometido: eso es lo pronosticado. 2: abajo, qué recepción cubre cada entrega pendiente.'),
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
d.text((M, 44), 'PUNTA DE LANZA · CAPTURAS PARA «LA DISTRIBUIDORA QUE DEJÓ DE VENDER A CIEGAS»', font=FH, fill=(20, 20, 20))
d.text((M, 80), 'Odoo Enterprise en línea, base de demostración con datos de ejemplo. Por autorizar.', font=FP, fill=(110, 110, 106))
d.line((M, 124, W - M, 124), fill=(20, 20, 20), width=2)
y = 150
for im2, tit, lp in bloques:
    hoja.paste(im2, (M, y)); y += im2.height + 18
    d.text((M, y), tit, font=FT, fill=(17, 17, 17)); y += 44
    for l in lp:
        d.text((M, y), l, font=FP, fill=(85, 85, 82)); y += 34
    y += 70
p = os.path.join(D, 'Capturas - La distribuidora que dejo de vender a ciegas.jpg')
hoja.save(p, quality=90); print(p, hoja.size)
hoja.resize((W // 2, alto // 2), Image.LANCZOS).save(os.path.join(D, 'hoja_vista.jpg'), quality=82)
