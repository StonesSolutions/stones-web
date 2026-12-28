"""«Cierre de año en Odoo» · reel en PAPEL RECORTADO BLANCO Y NEGRO (PUNTA DE LANZA · Fiscal y laboral) · 26 s · 1080×1920.
Un calendario de taco colgado en la pared, sobre un escritorio de papel. Cada pendiente del cierre es un objeto de papel que hace su acción.
Los objetos se animan «a doses» (12 poses por segundo); la cámara es multiplano (reloj de pared, repisa, cajas de archivo y primer plano).

GUION
  0.00–3.70  CALENDARIO (cerca). Se arrancan las hojas 28, 29 y 30; queda el 31 y le salen cinco pestañas.  «Antes del 31, / cinco pendientes / en tu Odoo.»
  3.70–4.50  La cámara baja al escritorio.
  4.50–6.45  Dos tiras dentadas, «Banco» y «Odoo», se acercan y embonan.          «1 · Bancos / conciliados.»
  7.05–9.65  Caen facturas, una por una, en el archivero «Odoo».                    «2 · Facturas / de proveedor / registradas.»
  10.25–12.35 Caen las cajas; la tabla de conteo se va palomeando.                  «3 · Inventario / contado.»
  12.95–16.60 La balanza: sale un papel de «Por cobrar», entra otro a «Por pagar», se nivela.   «4 · Por cobrar / y por pagar, / revisado.»
  16.60–17.35 La cámara sube al calendario.
  17.35–22.40 Las pestañas se palomean; cae el candado y se cierra sobre la hoja; un lápiz intenta mover y rebota.
              «5 · Fecha de bloqueo: / que nadie mueva / un año que ya cerró.»
  22.40–26.00 Toma abierta. Se arranca la hoja con su candado y aparece «1 ENE».  «Cierra en orden. / Abre en limpio.»
              Tarjeta: PUNTA DE LANZA · Fiscal y laboral · www.stones.mx/blog
Sale mudo (la música la elige Raúl).

  python3 reel.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel.py film                             video 9:16 y 4:5
"""
import os, sys, math, json, random, re, subprocess, time
import numpy as np, cv2
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 26.0
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
W0, W1, W2, G1, G2, G3, K1, K2 = '#FFFFFF', '#F2F2F2', '#E3E3E3', '#BDBDBD', '#8A8A8A', '#4A4A4A', '#1C1C1C', '#0B0B0B'   # papeles neutros: la portada no lleva color
LACA, GRIS = 'url(#laca)', 'url(#gris)'
JADE, JADE2, MARFIL, ORO, ORO2, DORADO = '#12805E', 'url(#jade)', '#F4F1E8', 'url(#oro)', 'url(#oro2)', '#D5B84F'   # acentos: jade = lo resuelto · dorado = lo más importante
YD = 1580                                   # canto del escritorio
XO = [-135, 315, 765, 1215]                  # centro de cada pendiente sobre el escritorio
CX, NY, KC = 940, 293, 1.27                 # eje del calendario y clavo (coordenadas propias) y su escala en el mundo

# ---------- tiempos ----------
A0, A1 = 3.70, 4.50
S2 = A1; B0 = S2 + 1.95; B1 = B0 + .60
S3 = B1; C0 = S3 + 2.60; C1 = C0 + .60
S4 = C1; D0 = S4 + 2.10; D1 = D0 + .60
S5 = D1; E0 = S5 + 3.65; E1 = E0 + .75
S6 = E1; F0 = S6 + 5.05; F1 = F0 + .80
T = dict(arr=[0.55, 1.25, 1.95], tabs=2.5, t1=0.08, t1x=A0, A0=A0, A1=A1, B0=B0, B1=B1, C0=C0, C1=C1, D0=D0, D1=D1, E0=E0, E1=E1, F0=F0, F1=F1,
         t2=S2 - .1, tira=S2 + .1, embona=S2 + .65, puntos=S2 + .9, e1=S2 + 1.5, t2x=B0,
         t3=S3 - .1, fac=[S3 + .15 + .38 * k for k in range(5)], e2=S3 + 2.05, t3x=C0,
         t4=S4 - .1, caja=[S4 + .02 + .13 * k for k in range(4)], chk=[S4 + .95 + .26 * k for k in range(4)], e3=S4 + 1.95, t4x=D0,
         t5=S5 - .1, sale=S5 + .8, entra=S5 + 1.7, nivel=S5 + 2.45, pchk=[S5 + 2.75, S5 + 2.95], e4=S5 + 3.2, t5x=E0,
         t6=S6 - .15, tabk=[S6 + .15 + .15 * k for k in range(4)] + [S6 + 1.95], cand=S6 + 1.05, cierra=S6 + 1.8,
         lap=S6 + 2.55, toque=[S6 + 2.95, S6 + 3.6], lapx=S6 + 4.15, t6x=F0,
         fin=F0 + .3, t7a=F0 + .58, t7b=F0 + .9, card=F0 + 1.7, dur=DUR)
ANIM, DES = [], []


def an(id, t, tipo='cae', ox=0.0, oy=0.0, **k):
    ANIM.append(dict(id=id, t=t, tipo=tipo, ox=ox, oy=oy, **k))


capa = lambda cuerpo, dx=5, dy=9, bl=8, op=.5, corte='corte2': '<g style="filter:drop-shadow(%dpx %dpx %dpx rgba(0,0,0,%.2f))"><g filter="url(#%s)">%s</g></g>' % (dx, dy, bl, op, corte, cuerpo)
sombra = lambda cuerpo, dx=3, dy=5, bl=4, op=.45: '<g style="filter:drop-shadow(%dpx %dpx %dpx rgba(0,0,0,%.2f))">%s</g>' % (dx, dy, bl, op, cuerpo)
rect = lambda x, y, w, h, f, rx=0, ex='': '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" %s/>' % (x, y, w, h, rx, f, ex)
oculto = lambda id, cuerpo: '<g id="%s" style="visibility:hidden">%s</g>' % (id, cuerpo)
txt = lambda x, y, s, cls, anchor='start', ex='': '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" %s>%s</text>' % (x, y, cls, anchor, ex, s)


def palomita(cx, cy, k, color, w):
    return '<path d="M%.1f %.1f l%.1f %.1f l%.1f %.1f" stroke="%s" stroke-width="%.1f" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' % (
        cx - .42 * k, cy + .04 * k, .30 * k, .32 * k, .56 * k, -.70 * k, color, w)


def etiqueta(n, cx, cy, t, r=21):
    """Ficha redonda con el número del pendiente; al cumplirse se voltea a negro brillante con palomita."""
    base = capa('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (cx, cy, r, W0), 2, 4, 3, .5) + txt(cx, cy + 8.5, str(n), 'et', 'middle')
    hecho = capa('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/><circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (cx, cy, r + 4, MARFIL, cx, cy, r, JADE), 2, 4, 3, .5) + palomita(cx, cy, r * .95, MARFIL, 5.5)
    an('etk%d' % n, t, 'voltea', cx, cy, base='etb%d' % n)
    return '<g><g id="etb%d">%s</g>%s</g>' % (n, base, oculto('etk%d' % n, hecho))


# ---------- el calendario de taco ----------
def hoja_cal(id, num, mes, fill, visible=False, antes=''):
    c = antes + capa(rect(640, 450, 600, 510, fill), 3, 5, 5, .38)
    c += '<g filter="url(#corte2)">%s%s</g>' % (txt(940, 760, num, 'nd', 'middle'), txt(950, 852, mes, 'md', 'middle'))
    return '<g id="%s"%s>%s</g>' % (id, '' if visible else ' style="visibility:hidden"', c)


def calendario():
    o, chips = [], []
    o.append('<path d="M692 346 L%d %d L1188 346" stroke="%s" stroke-width="3.5" fill="none" stroke-linejoin="round"/>' % (CX, NY, G1))
    o.append(capa(rect(618, 330, 644, 708, '#4A4A4A', 7), 9, 14, 14, .6))                                # respaldo de cartón
    for i in range(5):                                                                                 # el taco: cantos de las hojas que faltan
        o.append('<g id="tz%d">%s</g>' % (i, sombra(rect(639 + (i % 2) * 3, 956 + i * 10, 602 - (i % 2) * 5, 14, W1 if i % 2 == 0 else W2), 1, 2, 2, .35)))
    o.append(hoja_cal('hene', '1', 'ENE', W0))
    # pestañas: los cinco pendientes, pegadas a la hoja del 31
    tabs = []
    for i in range(5):
        y = 512 + i * 86
        forma = '<path d="M1232 %d h54 a10 10 0 0 1 10 10 v48 a10 10 0 0 1 -10 10 h-54 Z" fill="%%s"/>' % y
        base = capa(forma % W1, 3, 4, 4, .45) + txt(1266, y + 46, str(i + 1), 'tb', 'middle')
        hecho = capa(forma % (ORO if i == 4 else JADE), 3, 4, 4, .45) + palomita(1266, y + 34, 24, K2 if i == 4 else MARFIL, 6)
        tabs.append(oculto('tab%d' % i, '<g id="tbb%d">%s</g>' % (i, base) + oculto('tbk%d' % i, hecho)))
        an('tab%d' % i, T['tabs'] + .1 * i, 'lado', dx=-74, d=.3)
        an('tbk%d' % i, T['tabk'][i], 'voltea', 1266, y + 34, base='tbb%d' % i)
    o.append(hoja_cal('h31', '31', 'DIC', W1, antes=''.join(tabs)))
    o.append(hoja_cal('h30', '30', 'DIC', W2))
    o.append(hoja_cal('h29', '29', 'DIC', W1))
    o.append(hoja_cal('h28', '28', 'DIC', W0, visible=True))
    # restos de las hojas ya arrancadas, bajo el lomo
    r = random.Random(7); d = 'M640 452'
    x = 640
    while x < 1240:
        x = min(1240, x + r.randint(14, 38)); d += ' L%d %d' % (x, 462 + r.randint(0, 9))
    o.append(sombra('<path d="%s L1240 452 Z" fill="%s"/>' % (d, W2), 1, 2, 2, .4))
    # lomo de negro brillante con dos remaches
    lomo = rect(618, 330, 644, 126, LACA, 7) + ''.join('<circle cx="%d" cy="393" r="13" fill="%s"/><circle cx="%d" cy="393" r="5" fill="%s"/>' % (x, W1, x, K2) for x in (760, 1120))
    lomo += '<path d="M640 446 H1240" stroke="%s" stroke-width="2" stroke-dasharray="9 8" opacity=".55"/>' % G2
    o.append(capa(lomo, 4, 7, 7, .55))
    lomoj = rect(616, 328, 648, 130, JADE2, 7) + ''.join('<circle cx="%d" cy="393" r="13" fill="%s"/><circle cx="%d" cy="393" r="5" fill="%s"/>' % (x, MARFIL, x, '#0A5842') for x in (760, 1120))
    o.append(oculto('lomoj', capa(lomoj, 4, 7, 7, .55)))
    an('lomoj', T['fin'] + .5, 'cae', 940, 393, alto=150, giro=-4, d=.38)
    # pedacitos que saltan al arrancar
    for j in range(4):
        for k in range(3):
            a = 7 + 2 * k
            chips.append(dict(id='ch%d_%d' % (j, k), dx=(60 + 70 * k) * (1 if j % 2 == 0 else -1), dy=420 + 120 * k, r=140 - 90 * k, d=.42 + .06 * k))
            x0 = (1150 - 150 * k) if j % 2 == 0 else (730 + 150 * k)
            o.append(oculto('ch%d_%d' % (j, k), '<path d="M%d 462 l%d %d l%d %d Z" fill="%s"/>' % (x0, a, a + 5, a + 6, -a + 2, W0)))
    # candado de papel (cae en la escena 6; se va con la hoja)
    arco = capa('<path d="M888 900 V862 a52 52 0 0 1 104 0 V900" stroke="%s" stroke-width="23" fill="none"/>' % ORO2, 3, 5, 4, .5)
    cuerpo = capa(rect(848, 890, 184, 128, ORO, 15), 5, 8, 7, .55) + '<circle cx="940" cy="938" r="15" fill="%s"/><path d="M933 944 L927 986 H953 L947 944 Z" fill="%s"/>' % (K2, K2)
    chis = ''.join('<path d="M%d %d l%d %d" stroke="%s" stroke-width="7.5" stroke-linecap="round"/>' % (x, y, dx, dy, '#B08C2E')
                   for x, y, dx, dy in ((846, 842, -30, -22), (1034, 842, 30, -22), (822, 900, -36, 0), (1058, 900, 36, 0)))
    o.append('<clipPath id="bajolomo"><rect x="-600" y="455" width="3200" height="4200"/></clipPath><g clip-path="url(#bajolomo)"><g id="candadoT">%s</g></g>' % oculto('candado', '<g transform="translate(940 1018) scale(1.3) translate(-940 -1018)"><g id="arco">%s</g>%s%s</g>' % (arco, cuerpo, oculto('chis', chis))))
    estrella = lambda cx, cy, r: '<path d="M%d %d L%.1f %.1f L%d %d L%.1f %.1f L%d %d L%.1f %.1f L%d %d L%.1f %.1f Z" fill="%s"/>' % (
        cx, cy - r, cx + r * .2, cy - r * .2, cx + r, cy, cx + r * .2, cy + r * .2, cx, cy + r, cx - r * .2, cy + r * .2, cx - r, cy, cx - r * .2, cy - r * .2, ORO)
    for k, (cx, cy, r) in enumerate(((1330, 470, 62), (552, 900, 46), (1316, 700, 32))):
        o.append(oculto('des%d' % k, sombra(estrella(cx, cy, r), 2, 3, 3, .5)))
        DES.append(dict(id='des%d' % k, ox=cx, oy=cy))
    cal = '<g id="cal">%s</g>' % ''.join(o)
    cal += capa('<circle cx="%d" cy="%d" r="10" fill="%s"/>' % (CX, NY, W1), 2, 3, 3, .5)
    # el lápiz que intenta mover la hoja
    lz = rect(-318, -19, 264, 38, GRIS) + rect(-318, -6, 264, 6, '#E4E3DE', 0, 'opacity=".55"') + '<path d="M-54 -19 L0 0 L-54 19 Z" fill="%s"/><path d="M-17 -6 L0 0 L-17 6 Z" fill="%s"/>' % (W2, K2)
    lz += rect(-366, -19, 36, 38, K1, 6) + rect(-334, -19, 18, 38, W0)
    toque = ''.join('<path d="M%d %d l%d %d" stroke="%s" stroke-width="6" stroke-linecap="round"/>' % (x, y, dx, dy, K1) for x, y, dx, dy in ((12, -20, 12, -24), (24, -2, 28, -4), (16, 18, 20, 16)))
    cal += oculto('lapiz', '<g transform="translate(772 724) rotate(-33)">%s%s</g>' % (capa(lz, 4, 7, 6, .5), oculto('toque', toque)))
    cal = '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (540 - CX * KC, 169 - NY * KC, KC, cal)
    return cal, chips


# ---------- 1 · bancos: dos tiras dentadas que embonan ----------
def tira(x0, y0, ancho, alto, n, diente, abajo, par):
    w = ancho / n
    if abajo:
        d, yb = 'M%.1f %.1f H%.1f V%.1f' % (x0, y0, x0 + ancho, y0 + alto), y0 + alto
        yt = yb + diente
    else:
        d, yb = 'M%.1f %.1f H%.1f V%.1f' % (x0, y0 + alto, x0 + ancho, y0), y0
        yt = yb - diente
    for i in range(n - 1, -1, -1):
        xr, xl = x0 + (i + 1) * w, x0 + i * w
        d += (' H%.1f V%.1f H%.1f V%.1f H%.1f' % (xr - 1.5, yt, xl + 1.5, yb, xl)) if i % 2 == par else ' H%.1f' % xl
    return d + ' Z'


def bancos():
    X = XO[0]; x0, an_, n = X - 165, 330, 10
    o = [capa(rect(X - 186, 1215, 372, 365, '#555555', 9), 6, 9, 10, .55)]                               # tablero
    o.append(capa(rect(X - 34, 1198, 68, 30, LACA, 5), 2, 4, 3, .5))                                      # pinza
    ban = capa('<path d="%s" fill="%s"/>' % (tira(x0, 1290, an_, 70, n, 26, True, 0), W0), 4, 6, 6, .5)
    ban += txt(x0 + 22, 1338, 'Banco', 'lb') + ''.join(rect(x0 + 196 + 0, 1312 + 16 * k, 110 - 26 * k, 6, G1, 3) for k in range(3))
    odo = ''
    for idv, relleno, raya, vis in (('odk', LACA, G3, True), ('odj', JADE2, '#0A5842', False)):         # negra mientras está pendiente; jade al embonar
        v = capa('<path d="%s" fill="%s"/>' % (tira(x0, 1388, an_, 72, n, 26, False, 1), relleno), 4, 6, 6, .55)
        v += txt(x0 + 22, 1440, 'Odoo', 'lb', ex='style="fill:%s"' % (W1 if vis else MARFIL)) + ''.join(rect(x0 + 196, 1410 + 16 * k, 110 - 26 * k, 6, raya, 3) for k in range(3))
        odo += '<g id="%s"%s>%s</g>' % (idv, '' if vis else ' style="visibility:hidden"', v)
    o.append('<g id="todoo">%s</g><g id="tbanco">%s</g>' % (odo, ban))
    for i in range(n):                                                                                  # cada movimiento, casado
        cx = x0 + 33 * (i + .5)
        o.append(oculto('pt%d' % i, '<circle cx="%.1f" cy="1374" r="6" fill="%s"/>' % (cx, JADE if i % 2 == 0 else MARFIL)))
        an('pt%d' % i, T['puntos'] + .05 * i, 'sello', cx, 1374)
    o.append(etiqueta(1, X - 170, 1231, T['e1']))
    return ''.join(o)


# ---------- 2 · facturas de proveedor: caen una por una al archivero ----------
def facturas():
    X = XO[1]
    o = [capa(rect(X - 138, 1296, 276, 284, '#3C3C3C', 6), 6, 9, 10, .55)]                                # respaldo del archivero
    rots = [-3.2, 2.4, -1.6, 2.9, -0.6]
    for i in range(5):
        x, y = X - 122 + i * 5, 1250 + i * 14
        cx, cy = x + 115, y + 131
        c = rect(x, y, 230, 262, (W1, W2, W0, W2, W0)[i])
        c += rect(x + 18, y + 20, 74, 13, K1, 2) + rect(x + 168, y + 16, 44, 44, G1, 4)
        c += ''.join(rect(x + 18, y + 52 + 19 * k, (120, 92, 132, 104, 84, 126, 70)[k], 6, G1, 3) for k in range(7))
        c += rect(x + 18, y + 196, 194, 3, G2) + rect(x + 128, y + 208, 84, 9, K1, 2)
        sello = oculto('fs%d' % i, capa('<circle cx="%d" cy="%d" r="20" fill="%s"/>' % (x + 172, y + 122, JADE), 2, 3, 3, .45) + palomita(x + 172, y + 122, 19, MARFIL, 5.5))
        o.append(oculto('fac%d' % i, '<g transform="rotate(%.1f %d %d)">%s%s</g>' % (rots[i], cx, cy, capa(c, 4, 6, 6, .5), sello)))
        an('fs%d' % i, T['fac'][i] + .5, 'sello', x + 172, y + 122)
    # frente del archivero, de negro brillante, con su etiqueta
    fr = '<path d="M%d 1474 H%d a22 22 0 0 0 44 0 H%d V1580 H%d Z" fill="%s"/>' % (X - 152, X - 22, X + 152, X - 152, LACA)
    o.append(capa(fr, 5, 8, 8, .6))
    o.append('<g id="rotb">%s</g>' % (capa(rect(X - 46, 1508, 130, 46, W0, 4), 2, 3, 3, .45) + txt(X + 19, 1541, 'Odoo', 'od', 'middle')))
    o.append(oculto('rotj', capa(rect(X - 46, 1508, 130, 46, JADE, 4), 2, 3, 3, .45) + txt(X + 19, 1541, 'Odoo', 'od', 'middle', 'style="fill:%s"' % MARFIL)))
    an('rotj', T['fac'][0] + .5, 'voltea', X + 19, 1531, base='rotb')
    o.append(etiqueta(2, X - 104, 1531, T['e2']))
    return ''.join(o)


# ---------- 3 · inventario: cajas y tabla de conteo ----------
def inventario():
    X = XO[2]
    o = []
    cajas = [(X - 186, 1484, G1, 1.2), (X - 84, 1484, '#A3A3A3', -0.8), (X - 178, 1386, '#CFCFCF', -1.6), (X - 78, 1386, G1, 1.9)]
    for k, (x, y, f, r) in enumerate(cajas):
        c = rect(x, y, 96, 96, f, 3) + rect(x, y, 96, 22, '#8E8E8E' if f != '#A3A3A3' else '#7C7C7C', 3) + rect(x + 38, y, 20, 96, G3) + rect(x + 10, y + 56, 22, 26, W1, 2)
        dot = oculto('cd%d' % k, capa('<circle cx="%d" cy="%d" r="14" fill="%s"/>' % (x + 77, y + 62, JADE), 1, 2, 2, .5) + palomita(x + 77, y + 62, 13, MARFIL, 4.5))
        o.append(oculto('caja%d' % k, '<g transform="rotate(%.1f %d %d)">%s%s</g>' % (r, x + 48, y + 96, capa(c, 4, 6, 6, .5), dot)))
        an('caja%d' % k, T['caja'][k], 'cae', x + 48, y + 96, alto=440, giro=(-9, 8, 10, -8)[k], d=.5, ease='bounce.out')
    # tabla de conteo
    tx, ty = X + 30, 1278
    t = capa(rect(tx, ty, 160, 302, K1, 7), 6, 9, 9, .55) + capa(rect(tx + 9, ty + 26, 142, 266, W1, 3), 2, 3, 3, .4) + capa(rect(tx + 50, ty - 10, 60, 30, GRIS, 5), 2, 3, 3, .5)
    for k in range(4):
        y = ty + 50 + 60 * k
        ca = cajas[(2, 3, 0, 1)[k]]
        t += rect(tx + 20, y + 6, 24, 24, G1 if k != 1 else '#A3A3A3', 2) + rect(tx + 29, y + 6, 6, 24, G3) + rect(tx + 54, y + 10, 44, 6, G2, 3) + rect(tx + 54, y + 22, 30, 6, G1, 3)
        t += '<rect x="%d" y="%d" width="32" height="32" rx="4" fill="%s" stroke="%s" stroke-width="3"/>' % (tx + 108, y + 2, W0, K1)
        t += oculto('chk%d' % k, rect(tx + 106.5, y + 0.5, 35, 35, JADE, 5) + palomita(tx + 124, y + 18, 22, MARFIL, 5.5))
        an('chk%d' % k, T['chk'][k], 'sello', tx + 124, y + 18)
        an('cd%d' % ((2, 3, 0, 1)[k]), T['chk'][k] + .1, 'sello', ca[0] + 77, ca[1] + 62)
        if k < 3: t += rect(tx + 18, y + 46, 124, 2, G1)
    o.append(t)
    o.append(etiqueta(3, tx + 6, ty + 6, T['e3']))
    return ''.join(o)


# ---------- 4 · por cobrar y por pagar: la balanza ----------
def balanza():
    X = XO[3]; py, L = 1262, 128
    o = [capa('<path d="M%d %d L%d %d A70 70 0 0 1 %d %d Z" fill="%s"/>' % (X, py - 6, X - 30, py - 64, X + 30, py - 64, '#3A3A3A'), 3, 5, 5, .5)
         + rect(X - 2.5, py - 74, 5, 16, W0) + oculto('fielo', rect(X - 4, py - 77, 8, 20, DORADO, 2))]      # placa del fiel con su marca de nivel (dorada al nivelar)
    o.append(capa(rect(X - 7, py, 14, 1540 - py, W2), 4, 6, 6, .5))
    o.append(capa(rect(X - 66, 1534, 132, 46, LACA, 5), 4, 6, 6, .55))
    for lado, idg, nombre, n in ((-1, 'platoL', 'Por cobrar', 5), (1, 'platoR', 'Por pagar', 3)):
        ex = X + lado * L
        p = '<path d="M%d %d L%d 1380 M%d %d L%d 1380" stroke="%s" stroke-width="2.6" fill="none"/>' % (ex, py, ex - 54, ex, py, ex + 54, G1)
        tonos = (W1, W2, W0, W2, W1)
        offs = (-3, 4, -2, 5, 0)
        for k in range(n + (1 if lado > 0 else 0)):
            s = capa(rect(ex - 41 + offs[k % 5], 1380 - 15 * (k + 1), 82, 13, tonos[k % 5], 2) + rect(ex - 30 + offs[k % 5], 1385 - 15 * (k + 1), 26, 3.5, G2, 1), 2, 3, 2, .45)
            idp = ('sl%d' if lado < 0 else 'sr%d') % k
            o_ = '<g id="%s"%s>%s</g>' % (idp, ' style="visibility:hidden"' if (lado > 0 and k == n) else '', s)
            p += o_
        p += capa('<path d="M%d 1380 H%d Q%d 1414 %d 1414 Q%d 1414 %d 1380 Z" fill="%s"/>' % (ex - 62, ex + 62, ex + 40, ex, ex - 40, ex - 62, G1), 3, 5, 5, .5)
        p += capa(rect(ex - 60, 1426, 120, 34, W1, 4), 2, 4, 3, .45) + txt(ex, 1449.5, nombre, 'pl', 'middle')
        cid = 'pk%d' % (0 if lado < 0 else 1)
        p += oculto(cid, capa('<circle cx="%d" cy="1426" r="14" fill="%s"/>' % (ex + 57, JADE), 1, 2, 2, .5) + palomita(ex + 57, 1426, 13, MARFIL, 4.5))
        an(cid, T['pchk'][0 if lado < 0 else 1], 'sello', ex + 57, 1426)
        o.append('<g id="%s">%s</g>' % (idg, p))
    viga = capa(rect(X - L - 14, py - 7, 2 * L + 28, 14, W1, 5), 3, 5, 5, .5)
    viga += '<path d="M%d %d L%d %d L%d %d Z" fill="%s"/>' % (X - 6, py, X, py - 58, X + 6, py, W0)
    viga += '<circle cx="%d" cy="%d" r="13" fill="%s"/><circle cx="%d" cy="%d" r="4" fill="%s"/>' % (X, py, LACA, X, py, W1)
    viga += ''.join('<circle cx="%d" cy="%d" r="6" fill="%s"/>' % (X + s * L, py, G3) for s in (-1, 1))
    o.append('<g id="viga">%s</g>' % viga)
    o.append(oculto('nivel', ''.join('<path d="M%d %d l%d %d" stroke="%s" stroke-width="7.5" stroke-linecap="round"/>' % (X + dx, py - 86 + ay, lx, ly, DORADO) for dx, ay, lx, ly in ((-22, 4, -14, -16), (0, -6, 0, -24), (22, 4, 14, -16)))))
    o.append(etiqueta(4, X, 1557, T['e4'], r=18))
    return ''.join(o)


def mundo():
    cal, chips = calendario()
    o = [cal]
    # escritorio: canto claro y frente oscuro
    o.append(capa(rect(-1400, YD + 26, 4000, 2200, '#2C2C2C'), 0, -6, 10, .5, 'corte'))
    o.append(capa(rect(-1400, YD, 4000, 30, '#727272') + rect(-1400, YD, 4000, 5, '#A0A0A0'), 0, 6, 7, .55, 'corte'))
    for x in XO:
        o.append(capa(rect(x - 205, 1762, 410, 620, '#222222', 8), 0, -3, 4, .5) + capa(rect(x - 64, 1822, 128, 20, '#4A4A4A', 10), 2, 4, 4, .6))
    o.append(bancos()); o.append(facturas()); o.append(inventario()); o.append(balanza())
    return ''.join(o), chips


def repisa(seed, base, alto, ancho, tonos, lomo, hueco=.12):
    """Carpetas de pie al fondo del escritorio (silueta de papel oscuro, como la ciudad de la referencia)."""
    r = random.Random(seed); x = -760; o = []
    while x < 1900:
        if r.random() < hueco: x += r.randint(30, 90); continue
        w, h = r.randint(*ancho), r.randint(*alto); f = r.choice(tonos)
        inc = r.choice((0, 0, 0, 0, -7, 6))
        c = rect(x, base - h, w, h + 400, f, 3) + rect(x + w * .22, base - h + 22, w * .56, max(26, h * .22), lomo, 2) + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + w / 2, base - 34, w * .16, lomo)
        o.append('<g transform="rotate(%d %d %d)">%s</g>' % (inc, x + w / 2, base, c))
        x += w + r.randint(3, 9)
    return ''.join(o)


def cajas_archivo(seed, base):
    r = random.Random(seed); x = -760; o = []
    while x < 1900:
        if r.random() < .3: x += r.randint(60, 220); continue
        w, h = r.randint(150, 210), r.randint(96, 132); f = r.choice(('#222222', '#262626', '#1E1E1E'))
        c = rect(x, base - h, w, h + 400, f, 4) + rect(x - 5, base - h, w + 10, 22, '#2E2E2E', 3) + rect(x + w * .3, base - h + 44, w * .4, 26, '#3A3A3A', 13)
        if r.random() < .45:
            w2, h2 = w - r.randint(20, 50), r.randint(80, 104)
            c += rect(x + 12, base - h - h2, w2, h2, r.choice(('#252525', '#202020')), 4) + rect(x + 7, base - h - h2, w2 + 10, 20, '#303030', 3) + rect(x + 12 + w2 * .3, base - h - h2 + 40, w2 * .4, 22, '#3C3C3C', 11)
        o.append(c); x += w + r.randint(10, 40)
    return ''.join(o)


def reloj():
    cx, cy, R = 871, 752, 330
    c = '<circle cx="%d" cy="%d" r="%d" fill="#383838"/><circle cx="%d" cy="%d" r="%d" fill="none" stroke="#454545" stroke-width="14"/>' % (cx, cy, R, cx, cy, R - 20)
    for k in range(12):
        a = math.radians(30 * k)
        c += '<path d="M%.1f %.1f L%.1f %.1f" stroke="#525252" stroke-width="%d" stroke-linecap="round"/>' % (cx + (R - 52) * math.sin(a), cy - (R - 52) * math.cos(a), cx + (R - 86) * math.sin(a), cy - (R - 86) * math.cos(a), 12 if k % 3 == 0 else 7)
    c = capa(c, 6, 10, 14, .5, 'corte')
    c += '<g transform="rotate(-62 %d %d)">%s</g>' % (cx, cy, sombra(rect(cx - 8, cy - 150, 16, 170, '#555555', 8), 2, 3, 3, .4))
    c += '<g id="minutero">%s</g>' % sombra(rect(cx - 6, cy - 236, 12, 262, '#606060', 6), 2, 3, 3, .4)
    c += '<circle cx="%d" cy="%d" r="15" fill="#6A6A6A"/>' % (cx, cy)
    return c


def logo_blanco(x, y, ancho):
    s = open(ASS + 'pdl_linea_claro.svg', encoding='utf-8').read()
    cuerpo = re.sub(r'fill="#[0-9A-Fa-f]{3,6}"', 'fill="#FFFFFF"', re.search(r'<svg[^>]*>(.*)</svg>', s, re.S).group(1))
    k = ancho / 750.7
    return '<g transform="translate(%.1f %.1f) scale(%.4f)">%s</g>' % (x, y, k, cuerpo)


def tarjeta():
    x, y, w, h = 100, 1362, 880, 136
    c = capa(rect(x, y, w, h, ORO, 5), 6, 10, 10, .6) + capa(rect(x + 7, y + 7, w - 14, h - 14, LACA, 3), 1, 2, 2, .3)
    c += logo_blanco(x + 22, y + 27, 440)
    c += '<path d="M%d %d V%d" stroke="%s" stroke-width="2.5" opacity=".9"/>' % (x + 494, y + 30, y + h - 30, DORADO)
    c += txt(x + 522, y + 63, 'Fiscal y laboral', 'cs') + txt(x + 522, y + 106, 'www.stones.mx/blog', 'cu')
    an('cartela', T['card'], 'cae', x + 60, y + 30, alto=90, giro=-3, d=.42)
    return oculto('cartela', c)


def pagina():
    svg, chips = mundo()
    svg_tarjeta, svg_reloj = tarjeta(), reloj()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0B0B0B}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif}
svg{position:absolute;left:0;top:0}
svg text{font-family:Poppins;font-weight:500}
.nd{font-size:300px;letter-spacing:-.02em;fill:#0B0B0B}
.md{font-size:56px;letter-spacing:.34em;fill:#1C1C1C}
.tb{font-size:34px;fill:#0B0B0B}
.lb{font-size:34px;letter-spacing:.02em;fill:#0B0B0B}
.od{font-size:27px;letter-spacing:.03em;fill:#0B0B0B}
.pl{font-size:16.5px;letter-spacing:.03em;fill:#0B0B0B}
.et{font-size:24px;fill:#0B0B0B}
.cs{font-size:35px;letter-spacing:.01em;fill:#FFFFFF}.cu{font-size:29.5px;letter-spacing:.02em;fill:#F4F1E8;font-weight:400}
.tit{position:absolute;left:98px;font-weight:500;font-size:86px;line-height:1.13;letter-spacing:-.03em;color:#F4F1E8;filter:drop-shadow(4px 7px 5px rgba(0,0,0,.6))}
#t1{color:#F2F2F2}
.tit.b{font-size:78px;line-height:1.14}.tit.c{font-size:80px;line-height:1.13}.tit.d{font-size:72px;line-height:1.14}
.tit .w{display:inline-block;visibility:hidden;white-space:pre}
.tit .w.k{padding:0 .2em;border-radius:.15em;background:#555555;color:#F4F1E8;line-height:1.1}
.tit .w.k.kb{background:#F2F2F2;color:#0B0B0B}
.tit .w.k.kj{background:#12805E;color:#F4F1E8}
.tit .w.k.ko{background:linear-gradient(135deg,#F2DC92 0%,#D5B84F 30%,#B08C2E 52%,#E8CF78 74%,#C9A53F 100%);color:#0B0B0B}
.tit .w.num{width:1.24em;height:1.24em;line-height:1.26em;text-align:center;border-radius:50%;background:#FFFFFF;color:#0B0B0B;font-size:.82em;letter-spacing:0;margin-right:.02em;vertical-align:.04em}
'''
    defs = ('<linearGradient id="laca" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3A3A3A"/><stop offset=".26" stop-color="#0B0B0B"/><stop offset=".5" stop-color="#050505"/><stop offset=".72" stop-color="#2E2E2E"/><stop offset="1" stop-color="#080808"/></linearGradient>'
            '<linearGradient id="gris" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#D2D2D2"/><stop offset=".45" stop-color="#8A8A8A"/><stop offset=".7" stop-color="#B4B4B4"/><stop offset="1" stop-color="#6E6E6E"/></linearGradient>'
            '<radialGradient id="fondo" cx=".5" cy=".42" r=".85"><stop offset="0" stop-color="#404040"/><stop offset=".55" stop-color="#2A2A2A"/><stop offset="1" stop-color="#161616"/></radialGradient>'
            '<linearGradient id="oro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F2DC92"/><stop offset=".28" stop-color="#D5B84F"/><stop offset=".5" stop-color="#B08C2E"/><stop offset=".72" stop-color="#E8CF78"/><stop offset="1" stop-color="#A9872C"/></linearGradient>'
            '<linearGradient id="oro2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8CF78"/><stop offset=".45" stop-color="#A9872C"/><stop offset=".75" stop-color="#D5B84F"/><stop offset="1" stop-color="#B08C2E"/></linearGradient>'
            '<linearGradient id="jade" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#12805E"/><stop offset="1" stop-color="#0E6A4E"/></linearGradient>'
            '<filter id="corte" x="-6%" y="-6%" width="112%" height="112%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="8"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>'
            '<filter id="corte2" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="4.5"/></filter>'
            '<filter id="fibra" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9 .35" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .32 -.06"/></filter>'
            '<filter id="mota" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .2 -.05"/></filter>')
    lejos = capa(repisa(4, 1500, (190, 320), (44, 74), ('#363636', '#3C3C3C', '#313131', '#424242'), '#505050'), 4, 7, 9, .45, 'corte')
    cerca = capa(cajas_archivo(11, 1545), 5, 9, 10, .5, 'corte')

    def tit(id, cls, top, lineas):
        h = []
        for ln in lineas:
            h.append(' '.join('<span class="w%s"%s>%s</span>' % (CL.get(p[0], ''), ' id="k_%s"' % id if p[0] in '+^~' else '', p.lstrip('*+^~').replace('_', ' ')) for p in ln.split(' ')))
        return '<div class="tit %s" id="%s" style="top:%dpx">%s</div>' % (cls, id, top, '<br>'.join(h))
    AB = 1212
    CL = {'*': ' num', '+': ' k', '^': ' k ko', '~': ' k kb'}       # * número · + palabra clave (gris hasta que se resuelve) · ^ ficha dorada · ~ ficha blanca (portada)
    titulos = (tit('t1', '', 326, ['Antes del 31,', '~cinco_pendientes', 'en tu Odoo.'])
               + tit('t2', 'c', AB, ['*1 · Bancos', '+conciliados.'])
               + tit('t3', 'c', AB, ['*2 · Facturas', 'de proveedor', '+registradas.'])
               + tit('t4', 'c', AB, ['*3 · Inventario', '+contado.'])
               + tit('t5', 'c', AB, ['*4 · Por cobrar', 'y por pagar,', '+revisado.'])
               + tit('t6', 'd', 326, ['*5 · +Fecha_de_bloqueo:', 'que nadie mueva', 'un año que ya cerró.'])
               + tit('t7', 'b', 326, ['Cierra en orden.', 'Abre ^en_limpio.']))
    js = '''
const A=__ANIM__, CH=__CHIPS__, T=__T__, XO=__XO__, DES=__DES__;
const CAM={x:561,y:473,s:.97}, OBJ={sh:0,cal:0,bal:-9,min:0};
const capas=[...document.querySelectorAll('.capa')];
const el=id=>document.getElementById(id);
const cal=el('cal'), viga=el('viga'), pL=el('platoL'), pR=el('platoR'), minu=el('minutero');
function aplica(){
  capas.forEach(c=>{ const dx=parseFloat(c.dataset.dx), dy=parseFloat(c.dataset.dy), ds=parseFloat(c.dataset.ds);
    const cx=540+(CAM.x-540)*dx, cy=960+(CAM.y-960)*dy+OBJ.sh*(ds>0?1:0), s=1+(CAM.s-1)*ds;
    c.setAttribute('transform','translate('+(540-cx*s)+' '+(960-cy*s)+') scale('+s+')'); });
  cal.setAttribute('transform','rotate('+OBJ.cal+' 940 293)');
  const a=OBJ.bal*Math.PI/180, L=128;
  viga.setAttribute('transform','rotate('+OBJ.bal+' '+XO[3]+' 1262)');
  pL.setAttribute('transform','translate('+(L-L*Math.cos(a))+' '+(-L*Math.sin(a))+')');
  pR.setAttribute('transform','translate('+(L*Math.cos(a)-L)+' '+(L*Math.sin(a))+')');
  minu.setAttribute('transform','rotate('+OBJ.min+' 871 752)');
}
const tl=gsap.timeline({paused:true}), tc=gsap.timeline({paused:true});
A.forEach(a=>{ const e=el(a.id), o=a.ox+' '+a.oy;
  if(a.tipo=='voltea'){ const b=el(a.base);
    tl.to(b,{scaleX:.08,svgOrigin:o,duration:.085,ease:'power2.in'},a.t); tl.set(b,{visibility:'hidden'},a.t+.085); tl.set(e,{visibility:'visible'},a.t+.085);
    tl.fromTo(e,{scaleX:.08,scaleY:1.12,svgOrigin:o},{scaleX:1,scaleY:1,duration:.25,ease:'back.out(3.2)',immediateRender:false},a.t+.085); return; }
  tl.set(e,{visibility:'visible'},a.t);
  if(a.tipo=='cae')   tl.fromTo(e,{y:-(a.alto||46),rotation:(a.giro||-6),svgOrigin:o},{y:0,rotation:0,duration:a.d||.34,ease:a.ease||'back.out(2.2)',immediateRender:false},a.t);
  if(a.tipo=='lado')  tl.fromTo(e,{x:a.dx},{x:0,duration:a.d||.34,ease:'back.out(1.6)',immediateRender:false},a.t);
  if(a.tipo=='sello') tl.fromTo(e,{scale:1.45,rotation:-14,svgOrigin:o},{scale:1,rotation:0,duration:.17,ease:'power2.out',immediateRender:false},a.t);
  if(a.fuera!=null){ tl.to(e,{y:70,rotation:9,svgOrigin:o,duration:.17,ease:'power2.in'},a.fuera); tl.set(e,{visibility:'hidden'},a.fuera+.17); }
});
const golpe=(t,a)=>{ tl.to(OBJ,{sh:-a,duration:.08,ease:'none'},t); tl.to(OBJ,{sh:0,duration:.25,ease:'power3.out'},t+.08); };
// ---- títulos: las palabras se colocan una por una ----
const pon=(id,t,cada,desde,hasta)=>{ [...document.querySelectorAll('#'+id+' .w')].slice(desde||0,hasta).forEach((w,i)=>{ const tt=t+i*(cada||.07);
  tl.set(w,{visibility:'visible'},tt); tl.fromTo(w,{y:-18,rotation:-4},{y:0,rotation:0,duration:.25,ease:'back.out(2.6)',immediateRender:false},tt); }); };
const quita=(id,t)=>{ const w=document.querySelectorAll('#'+id+' .w'); tl.to(w,{y:26,rotation:3,duration:.16,ease:'power2.in',stagger:.012},t-.18); tl.set(w,{visibility:'hidden'},t+.1); };
pon('t1',T.t1); quita('t1',T.t1x);
pon('t2',T.t2); quita('t2',T.t2x);
pon('t3',T.t3); quita('t3',T.t3x);
pon('t4',T.t4); quita('t4',T.t4x);
pon('t5',T.t5); quita('t5',T.t5x);
pon('t6',T.t6); quita('t6',T.t6x);
pon('t7',T.t7a,.07,0,3); pon('t7',T.t7b,.07,3);
const tinta=(id,t,cls)=>{ const w=el('k_'+id); tl.set(w,{attr:{class:'w k '+cls}},t); tl.fromTo(w,{scale:1.16},{scale:1,duration:.17,ease:'power2.out',immediateRender:false},t); };
tinta('t2',T.embona+.085,'kj'); tinta('t3',T.fac[0]+.5,'kj'); tinta('t4',T.chk[0],'kj'); tinta('t5',T.nivel,'kj'); tinta('t6',T.cierra+.085,'ko');
// ---- el reloj de pared marca cada pulso ----
for(let k=1;k<36;k++) tl.to(OBJ,{min:6*k,duration:.17,ease:'back.out(3)'},k*.75);
// ---- calendario: se arrancan las hojas ----
const arranca=(ids,t,dir,sig,j)=>{ const ox=(dir>0?640:1240)+' 452';
  if(sig) tl.set(el(sig),{visibility:'visible'},t);
  ids.forEach(id=>{ const e=el(id);
    tl.to(e,{rotation:8*dir,svgOrigin:ox,duration:.17,ease:'power2.in'},t);
    tl.to(e,{rotation:36*dir,x:170*dir,y:1800,svgOrigin:ox,duration:.75,ease:'power2.in'},t+.17);
    tl.set(e,{autoAlpha:0},t+.95); });
  tl.to(OBJ,{cal:-1.5*dir,duration:.17,ease:'power2.out'},t); tl.to(OBJ,{cal:0,duration:1.1,ease:'elastic.out(1,.3)'},t+.17);
  tl.set('#tz'+(4-j),{visibility:'hidden'},t+.17);
  CH.filter(c=>c.id.startsWith('ch'+j+'_')).forEach(c=>{ const e=el(c.id); tl.set(e,{visibility:'visible'},t+.08);
    tl.to(e,{x:c.dx,y:c.dy,rotation:c.r,duration:c.d,ease:'power2.in'},t+.08); tl.set(e,{visibility:'hidden'},t+.08+c.d); });
};
arranca(['h28'],T.arr[0],1,'h29',0); arranca(['h29'],T.arr[1],-1,'h30',1); arranca(['h30'],T.arr[2],1,'h31',2);
// ---- 1 · bancos ----
gsap.set('#tbanco',{x:-78,y:-46,rotation:-6,svgOrigin:(XO[0])+' 1330'}); gsap.set('#todoo',{x:78,y:44,rotation:5,svgOrigin:(XO[0])+' 1424'});
tl.to('#tbanco',{x:0,y:-30,rotation:0,duration:.34,ease:'power3.out'},T.tira); tl.to('#todoo',{x:0,y:30,rotation:0,duration:.34,ease:'power3.out'},T.tira+.12);
tl.to('#tbanco',{y:0,duration:.25,ease:'back.out(3)'},T.embona); tl.to('#todoo',{y:0,duration:.25,ease:'back.out(3)'},T.embona); golpe(T.embona+.09,6);
tl.set('#odk',{visibility:'hidden'},T.embona+.085); tl.set('#odj',{visibility:'visible'},T.embona+.085);
// ---- 2 · facturas ----
T.fac.forEach((t,i)=>{ const e=el('fac'+i), o=(XO[1]-7+i*5)+' '+(1381+i*14);
  tl.set(e,{visibility:'visible'},t);
  tl.fromTo(e,{y:-700,x:(i%2?46:-40),rotation:(i%2?13:-11),svgOrigin:o},{y:10,x:0,rotation:0,duration:.3,ease:'power2.in',immediateRender:false},t);
  tl.to(e,{y:0,duration:.17,ease:'back.out(3)'},t+.3); });
// ---- 3 · inventario: las cajas de arriba brincan al contarlas ----
[2,3].forEach((c,k)=>{ tl.to('#caja'+c,{y:-12,duration:.085,ease:'power2.out'},T.chk[k]); tl.to('#caja'+c,{y:0,duration:.17,ease:'bounce.out'},T.chk[k]+.085); });
// ---- 4 · balanza ----
tl.to('#sl4',{x:-26,y:-64,rotation:-14,svgOrigin:(XO[3]-128)+' 1311',duration:.17,ease:'power2.out'},T.sale);
tl.to('#sl4',{x:-460,y:-250,rotation:-80,duration:.42,ease:'power2.in'},T.sale+.17); tl.set('#sl4',{visibility:'hidden'},T.sale+.6);
tl.to(OBJ,{bal:-4.5,duration:.8,ease:'elastic.out(1,.4)'},T.sale+.12);
tl.set('#sr3',{visibility:'visible'},T.entra);
tl.fromTo('#sr3',{y:-560,x:60,rotation:18,svgOrigin:(XO[3]+128)+' 1326'},{y:0,x:0,rotation:0,duration:.3,ease:'power2.in',immediateRender:false},T.entra);
tl.to(OBJ,{bal:0,duration:1.2,ease:'elastic.out(1.35,.3)'},T.entra+.3);
tl.set('#fielo',{visibility:'visible'},T.nivel); tl.set('#nivel',{visibility:'visible'},T.nivel); tl.fromTo('#nivel',{scale:.5,svgOrigin:XO[3]+' 1188'},{scale:1,duration:.17,ease:'back.out(3)',immediateRender:false},T.nivel); tl.set('#nivel',{visibility:'hidden'},T.nivel+.42);
// ---- 5 · candado ----
gsap.set('#arco',{y:-26,rotation:-30,svgOrigin:'992 900'});
tl.set('#candado',{visibility:'visible'},T.cand);
tl.fromTo('#candado',{y:-640,rotation:-14,svgOrigin:'940 960'},{y:0,rotation:0,duration:.42,ease:'back.out(1.5)',immediateRender:false},T.cand);
tl.to(OBJ,{cal:1.8,duration:.12,ease:'power2.out'},T.cand+.3); tl.to(OBJ,{cal:0,duration:1.0,ease:'elastic.out(1,.3)'},T.cand+.42); golpe(T.cand+.3,7);
tl.to('#arco',{rotation:0,duration:.17,ease:'power2.in'},T.cierra-.17); tl.to('#arco',{y:0,duration:.085,ease:'power3.in'},T.cierra);
golpe(T.cierra+.085,10); tl.set('#chis',{visibility:'visible'},T.cierra+.085); tl.set('#chis',{visibility:'hidden'},T.cierra+.26);
// el lápiz intenta mover la hoja: toca dos veces, el candado se sacude y no cede
const LZ=d=>({x:-.839*d,y:.545*d});
gsap.set('#lapiz',LZ(620));
tl.set('#lapiz',{visibility:'visible'},T.lap); tl.to('#lapiz',Object.assign({duration:.34,ease:'power3.out'},LZ(44)),T.lap);
T.toque.forEach(t=>{ tl.to('#lapiz',Object.assign({duration:.085,ease:'power2.in'},LZ(0)),t); tl.to('#lapiz',Object.assign({duration:.25,ease:'power2.out'},LZ(60)),t+.085);
  tl.set('#toque',{visibility:'visible'},t+.085); tl.set('#toque',{visibility:'hidden'},t+.26);
  [7,-5,3,0].forEach((r,i)=>tl.to('#candado',{rotation:r,svgOrigin:'940 960',duration:.085,ease:'none'},t+.085+.085*i));
  tl.to(OBJ,{cal:.9,duration:.085,ease:'power2.out'},t+.085); tl.to(OBJ,{cal:0,duration:.6,ease:'elastic.out(1,.3)'},t+.17); });
tl.to('#lapiz',Object.assign({rotation:-7,svgOrigin:'772 724',duration:.4,ease:'power2.in'},LZ(700)),T.lapx); tl.set('#lapiz',{visibility:'hidden'},T.lapx+.42);
// ---- final: se arranca la hoja con su candado y aparece 1 ENE ----
arranca(['h31','candadoT'],T.fin,1,'hene',3);
DES.forEach((d,i)=>{ const e=el(d.id), t=T.card+.75+.34*i, o=d.ox+' '+d.oy;
  tl.set(e,{visibility:'visible'},t); tl.fromTo(e,{scale:.2,rotation:-40,svgOrigin:o},{scale:1,rotation:0,duration:.17,ease:'back.out(2)',immediateRender:false},t);
  tl.to(e,{scale:.72,rotation:22,svgOrigin:o,duration:.25,ease:'sine.inOut'},t+.25); tl.to(e,{scale:0,rotation:45,svgOrigin:o,duration:.17,ease:'power2.in'},t+.5); tl.set(e,{visibility:'hidden'},t+.67); });
tl.set({}, {}, T.dur);
// ---- cámara multiplano (continua) ----
const cam=(t0,t1,p,e)=>tc.to(CAM,Object.assign({duration:t1-t0,ease:e||'sine.inOut'},p),t0);
const D=i=>({x:XO[i],y:1500,s:2.2}), D2=i=>({x:XO[i]+6,y:1497,s:2.27});
cam(0,T.A0,{x:561,y:469,s:1.005});
cam(T.A0,T.A1,D(0),'power3.inOut');
cam(T.A1,T.B0,D2(0));
[[T.B0,T.B1,T.C0],[T.C0,T.C1,T.D0],[T.D0,T.D1,T.E0]].forEach((k,i)=>{ const m=(k[0]+k[1])/2;
  tc.to(CAM,{x:XO[i+1],y:1500,duration:k[1]-k[0],ease:'power2.inOut'},k[0]);
  tc.to(CAM,{s:2.06,duration:m-k[0],ease:'sine.inOut'},k[0]); tc.to(CAM,{s:2.2,duration:k[1]-m,ease:'sine.inOut'},m);
  cam(k[1],k[2],D2(i+1)); });
cam(T.E0,T.E1,{x:561,y:510,s:1.02},'power3.inOut');
cam(T.E1,T.F0,{x:561,y:505,s:1.04});
cam(T.F0,T.F1,{x:540,y:919,s:.56},'power2.inOut');
cam(T.F1,T.dur,{x:540,y:917,s:.572});
tc.set({}, {}, T.dur);
window.camT = t => { tc.time(Math.max(0,t),false); return [CAM.x,CAM.y,CAM.s]; };
window.setT = t => { const q=Math.floor(t*12+1e-4)/12; tl.time(Math.max(0,q),false); tc.time(Math.max(0,t),false); aplica();
  return q.toFixed(4)+'|'+CAM.x.toFixed(2)+'|'+CAM.y.toFixed(2)+'|'+CAM.s.toFixed(4); };
window.setT(0);
'''.replace('__ANIM__', json.dumps(ANIM)).replace('__CHIPS__', json.dumps(chips)).replace('__T__', json.dumps(T)).replace('__XO__', json.dumps(XO)).replace('__DES__', json.dumps(DES))
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + defs + '</defs><rect width="1080" height="1920" fill="url(#fondo)"/>'
         '<g class="capa" data-dx=".3" data-dy=".6" data-ds=".4">' + svg_reloj + '</g>'
         '<g class="capa" data-dx=".5" data-dy=".7" data-ds=".6">' + lejos + '</g>'
         '<g class="capa" data-dx=".75" data-dy=".85" data-ds=".8">' + cerca + '</g>'
         '<g class="capa" data-dx="1" data-dy="1" data-ds="1">' + svg + '</g>'
         '<g class="capa" data-dx="0" data-dy="0" data-ds="0">' + svg_tarjeta + '</g></svg>'
         + titulos +
         '<svg width="1080" height="1920" style="pointer-events:none"><defs>' + defs + '</defs><rect width="1080" height="1920" filter="url(#fibra)" style="mix-blend-mode:multiply"/>'
         '<rect width="1080" height="1920" filter="url(#mota)" style="mix-blend-mode:soft-light"/></svg>'
         '<script>' + open(GSAP).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'papel.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


VENT = [(A0 + .12, A1 - .12), (B0 + .12, B1 - .12), (C0 + .12, C1 - .12), (D0 + .12, D1 - .12), (E0 + .12, E1 - .17), (F0 + .12, F0 + .58)]
barrido = lambda t: any(a <= t < b for a, b in VENT)     # viajes de cámara sin titular en pantalla: ahí va el desenfoque de movimiento


def estela(im, c, a, b):
    """Desenfoque de movimiento de cámara: promedia el cuadro (cámara c) recolocado entre las cámaras a y b (inicio y fin del obturador)."""
    def M(q):
        k = q[2] / c[2]
        return np.float32([[k, 0, 540 * (1 - k) + (c[0] - q[0]) * q[2]], [0, k, 960 * (1 - k) + (c[1] - q[1]) * q[2]]])
    Ma, Mb = M(a), M(b)
    d = max(float(np.hypot(*(Ma @ np.float32([x, y, 1]) - Mb @ np.float32([x, y, 1])))) for x in (0, W) for y in (0, H))
    if d < 2.5: return im
    N = int(min(72, max(3, d / 2.5)))
    acc = np.zeros((H, W, 3), np.float32)
    for j in range(N):
        u = (j + .5) / N
        cv2.accumulate(cv2.warpAffine(im, Ma * (1 - u) + Mb * u, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), acc)
    return cv2.convertScaleAbs(acc, alpha=1.0 / N)


def filma(html, salida=None, cuadros=None, carpeta=None, medir=False):
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=1.6)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.goto('file://' + html); pg.wait_for_timeout(700); pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
        if medir:
            for q in pg.evaluate('''[...document.querySelectorAll('.tit')].map(e=>{const r=[...e.querySelectorAll('.w')].map(w=>w.getBoundingClientRect());
                return [e.id, Math.round(Math.min(...r.map(x=>x.left))), Math.round(Math.min(...r.map(x=>x.top))), Math.round(Math.max(...r.map(x=>x.right))), Math.round(Math.max(...r.map(x=>x.bottom)))]})'''):
                print('título %s: x %d–%d · y %d–%d' % (q[0], q[1], q[3], q[2], q[4]))
            b.close(); return
        memo = {'k': None, 'im': None, 'n': 0}

        def foto(t):
            k = pg.evaluate('setT(%f)' % t)
            if k != memo['k']:                                   # cámara quieta y misma pose: el cuadro es el mismo (se reutiliza)
                memo['im'] = cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=94), np.uint8), cv2.IMREAD_COLOR); memo['k'] = k; memo['n'] += 1
            return memo['im']

        def cuadro(n):
            t = n / FPS
            if barrido(t):
                h = 0.25 / FPS
                a, b_ = pg.evaluate('camT(%f)' % (t - h)), pg.evaluate('camT(%f)' % (t + h))
                im = foto(t)
                im = estela(im, [float(v) for v in memo['k'].split('|')[1:]], a, b_)
            else:
                im = foto(t)
            return ac.grano(im, n)
        if cuadros:
            os.makedirs(carpeta, exist_ok=True); rutas = []
            for t in sorted(cuadros):
                r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, cuadro(int(round(t * FPS))), [cv2.IMWRITE_JPEG_QUALITY, 90]); rutas.append(r)
            b.close(); return rutas
        import hashlib, shutil
        t0 = time.time(); tmp = salida[:-4] + '.tmp.mp4'
        carp = os.path.join(AQUI, 'cuadros'); marca = hashlib.md5(open(html, 'rb').read()).hexdigest()
        if os.path.isdir(carp) and (not os.path.exists(carp + '/MARCA') or open(carp + '/MARCA').read() != marca): shutil.rmtree(carp)
        os.makedirs(carp, exist_ok=True); open(carp + '/MARCA', 'w').write(marca)
        N = int(round(DUR * FPS)); hechos = 0
        for n in range(N):
            r = os.path.join(carp, '%04d.jpg' % n)
            if os.path.exists(r): continue
            cv2.imwrite(r[:-4] + '.tmp.jpg', cuadro(n), [cv2.IMWRITE_JPEG_QUALITY, 97]); os.replace(r[:-4] + '.tmp.jpg', r); hechos += 1
            if n % 30 == 0: print('cuadro %d de %d · %.0f s' % (n, N, time.time() - t0), flush=True)
        b.close()
        rc = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(carp, '%04d.jpg'), '-frames:v', str(N), '-c:v', 'libx264', '-crf', '20',
                             '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp]).returncode
        if rc == 0: os.replace(tmp, salida)
        print('filmado rc=%d en %.0f s · %d cuadros nuevos' % (rc, time.time() - t0, hechos), flush=True)
        return rc


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    elif sys.argv[1] == 'mide':
        filma(html, medir=True)
    elif sys.argv[1] == 'portada':
        r = filma(html, cuadros=[float(sys.argv[2]) if len(sys.argv) > 2 else 3.4], carpeta=os.path.join(AQUI, 'rev'))
        im = cv2.imread(r[0]); d = im.astype(np.int16)
        print('portada · diferencia máxima entre canales (0 = sin color):', int(max(np.abs(d[:, :, 0] - d[:, :, 1]).max(), np.abs(d[:, :, 1] - d[:, :, 2]).max())))
        cv2.imwrite(os.path.join(AQUI, 'portada 9x16.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(os.path.join(AQUI, 'portada 4x5.jpg'), im[285:1635], [cv2.IMWRITE_JPEG_QUALITY, 95])
    else:
        final = os.path.join(AQUI, 'PUNTA DE LANZA - Cierre de ano en Odoo - reel 9x16.mp4')
        if filma(html, final) != 0: sys.exit(1)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'PUNTA DE LANZA - Cierre de ano en Odoo - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(AQUI, 'cuadros', '%04d.jpg'), '-frames:v', str(int(round(DUR * FPS))), '-vf', 'crop=1080:1350:0:285',
                        '-c:v', 'libx264', '-crf', '20', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final, flush=True)
