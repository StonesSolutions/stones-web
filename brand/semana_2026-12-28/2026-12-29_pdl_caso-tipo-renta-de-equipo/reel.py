"""«Caso tipo · renta de equipo» · reel en PLANO A LÍNEA, blanco y negro (PUNTA DE LANZA · Caso de éxito) · 24.9 s · 1080×1920.
Dibujo de arquitecto en 2D: tinta blanca sobre papel negro. COLOR (regla del 28 dic): el color llega con la solución.
  · Tiempos 1 a 3 (0–11.4 s): blanco, negro y grises puros; la frase clave de cada titular va subrayada en blanco. La portada sale del segundo 1.98.
  · Desde el tiempo 4: DORADO (#D5B84F) para lo más importante (hojas de contrato, etiquetas colgadas, disco y proyección del portón, fichas
    «con contrato.» y «se cobra.», filete de la cartela) y JADE (#12805E / #1DB888) para lo que ya está en orden (celdas facturadas, cursor,
    leyenda, ficha «facture solo,», siluetas de lo que salió con contrato).
Arriba, el alzado del patio de una empresa que renta equipo; abajo, el cuadro de cobro por periodo. Una cámara recorre la lámina.
CASO TIPO, ilustrativo: sin cliente real, sin cifras. El rótulo «Caso tipo · ilustrativo» va todo el reel, siempre encima del titular
(arriba en los tiempos 1, 2, 5 y 6; abajo en los tiempos 3 y 4; al cambiar, primero aparece el nuevo y después se va el anterior).

GUION
  0.00–3.55  PATIO. Se trazan andamio, generador y compresora; la compresora sale por el portón y deja su silueta punteada.
             El cuadro de abajo está vacío: lo que salió no dejó huella.  «Rentaba equipo. / Cobraba a mano.»
  3.55–7.75  DETALLE 01 (oficina): escritorio en planta, pila de hojas; alguien toma cada hoja y un lápiz traza la factura renglón por renglón.
             «Cada mes, alguien / armaba las facturas / una por una.»
  7.75–11.4  CUADRO. Una barra por equipo: periodos rayados (cobrados a mano) y huecos punteados con «?». La silueta de la compresora late.
             «Equipo fuera sin contrato. / Periodos sin cobrar.»
  11.4–16.6  A cada equipo se le dibuja su contrato; los periodos se llenan solos, a ritmo, con celdas blancas; los huecos se cierran.
             «La decisión: / que cada contrato / facture solo, cada periodo.»
  16.6–20.3  PATIO. El generador sale con su etiqueta colgada; el portón marca palomita y baja una línea de proyección al periodo 6.
             «Lo que sale del patio, / sale con contrato.»
  20.3–24.9  Lámina completa: sale el andamio con etiqueta, palomita, se llena su periodo.  «Lo que se renta, / se cobra.»
             Cartela: PUNTA DE LANZA · Caso de éxito · Caso tipo, sin datos de un cliente real · www.stones.mx/blog
Sale mudo (la música la elige Raúl).

  python3 reel.py snap 0.1,1.5,...  [etiqueta]     cuadros de revisión
  python3 reel.py film                             video 9:16 y 4:5
  python3 hoja.py                                  hoja_final.jpg a partir del MP4 ya filmado
"""
import os, sys, math, json, random, re, subprocess, time
import numpy as np, cv2
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 24.9
G = 940                                                          # piso del patio
INK, PAPEL, BLANCO, NEGRO, CUERPO = '#F2F2F2', '#0B0B0B', '#FFFFFF', '#0B0B0B', '#242424'   # tinta y grises neutros (la portada es blanco y negro puro)
ORO, ORO2, JADE, JADEB, MARFIL = '#D5B84F', '#B9973A', '#12805E', '#1DB888', '#F4F1E8'         # acentos: dorado = lo más importante; jade = lo que ya está en orden
HOJA, HOJA2, GRIS, LLANTA = '#EDEDED', '#A2A2A2', '#343434', '#141414'
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
LETRA = '/home/claude/animaciones/movimiento/letra.js'
rnd = random.Random(11)

# ---- cuadro de cobro por periodo
TX0, TX1, TY0, RY0, RH = 100, 876, 1040, 1082, 62
CX0, CW, BH = 384, 82, 40
RY = [RY0 + RH * i for i in range(3)]
TB = RY0 + 3 * RH
NOM, LET = ['Andamio', 'Generador', 'Compresora'], 'ABC'
EQX = [265, 432, 640]                                            # centro de cada equipo en el patio
PX = CX0 + CW * 5 + CW / 2                                       # 835: eje del portón = centro del periodo 6
HUECOS = [(0, 2), (1, 1), (1, 4), (2, 3), (2, 4)]
# ---- detalle 01
DX, DY, DR = -430, 850, 230

# ---- tiempos
T = dict(pl1=2.0, sale1=2.2, whip0=3.55, whip1=4.2, fac=[4.3, 5.85, 7.4], baja0=7.75, baja1=8.45, bar=8.35, hue=9.6, ley=9.25,
         dec0=11.4, dec1=12.1, con=12.15, fil=13.3, paso=0.42, ley2=14.5, sube0=16.6, sube1=17.3, tagB=17.3, pl2=17.5, saleB=17.85, durB=1.4,
         per6=18.2, abre0=19.3, abre1=20.3, tagA=19.75, saleA=20.2, durA=1.5, car=21.9)
T['cruzaB'] = T['saleB'] + T['durB'] * math.sqrt((PX - EQX[1]) / 760.0)          # el rodado acelera (power1.in): t = t0 + d·√fracción
T['cruzaA'] = T['saleA'] + T['durA'] * math.sqrt((PX - EQX[0]) / 880.0)
CAM = [(0.0, 2.0, (434, 880, 1.56), (435, 880, 1.565), 'sine.inOut'),          # casi quieta y con aire a los lados: de aquí sale la portada (segundo 1.98)
       (2.0, T['whip0'], (435, 880, 1.565), (700, 880, 1.62), 'power2.inOut'),
       (T['whip0'], T['whip1'], (700, 880, 1.62), (DX, 792, 1.68), 'power3.inOut'),
       (T['whip1'], T['baja0'], (DX, 792, 1.68), (DX, 792, 1.71), 'sine.inOut'),
       (T['baja0'], T['baja1'], (DX, 792, 1.71), (500, 1142, 1.23), 'power3.inOut'),
       (T['baja1'], T['dec0'], (500, 1142, 1.23), (500, 1144, 1.25), 'sine.inOut'),
       (T['dec0'], T['dec1'], (500, 1144, 1.25), (345, 1206, 2.2), 'power2.inOut'),
       (T['dec1'], T['fil'], (345, 1206, 2.2), (350, 1206, 2.24), 'sine.inOut'),
       (T['fil'], 15.5, (350, 1206, 2.24), (630, 1224, 2.0), 'sine.inOut'),
       (15.5, T['sube0'], (630, 1224, 2.0), (634, 1224, 2.03), 'sine.inOut'),
       (T['sube0'], T['sube1'], (634, 1224, 2.03), (460, 900, 1.5), 'power2.inOut'),
       (T['sube1'], T['abre0'], (460, 900, 1.5), (746, 900, 1.5), 'sine.inOut'),
       (T['abre0'], T['abre1'], (746, 900, 1.5), (540, 960, 1.0), 'power2.inOut'),
       (T['abre1'], DUR, (540, 960, 1.0), (540, 963, 1.028), 'sine.inOut')]


def at(t=None, d=None, x=None, cls=''):
    """Atributos de animación: t = cuándo se traza, d = cuánto tarda, x = cuándo se borra."""
    s = ' class="ln%s%s"' % (' tr' if t is not None else '', (' ' + cls) if cls else '')
    if t is not None: s += ' data-t="%.3f"' % t
    if d is not None: s += ' data-d="%.3f"' % d
    if x is not None: s += ' data-x="%.3f"' % x
    return s


def L(x1, y1, x2, y2, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, dash=None, over=0.0):
    """Línea con pulso de mano: un arco apenas perceptible y, si se pide, las puntas pasadas como en un croquis."""
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1.0
    if over:
        a, b = over * rnd.uniform(.5, 1.2), over * rnd.uniform(.5, 1.2)
        x1, y1, x2, y2 = x1 - dx / n * a, y1 - dy / n * a, x2 + dx / n * b, y2 + dy / n * b
    j = min(1.5, n * 0.004) * rnd.uniform(-1, 1)
    mx, my = (x1 + x2) / 2 - dy / n * j, (y1 + y2) / 2 + dx / n * j
    return '<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="none"%s%s/>' % (
        x1, y1, mx, my, x2, y2, c, w, op, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x))


def P(dd, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, fill='none', dash=None):
    return '<path d="%s" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="%s"%s%s/>' % (dd, c, w, op, fill, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x))


def R(x, y, w, h, sw=2.0, op=1.0, **k):
    return P('M%.1f %.1f h%.1f v%.1f h%.1f Z' % (x, y, w, h, -w), sw, op, **k)


def O(cx, cy, r, w=1.6, op=1.0, fill='none', t=None, dash=None, extra=''):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" stroke="%s" class="ln%s" %s style="--w:%.2f" opacity="%.2f" fill="%s"%s %s/>' % (
        cx, cy, r, INK, ' ap' if t is not None else '', 'data-t="%.3f"' % t if t is not None else '', w, op, fill, ' stroke-dasharray="%s"' % dash if dash else '', extra)


def ap(t, cuerpo, x=None, extra=''):
    """Grupo que aparece en t (y, si se pide, se va en x)."""
    return '<g class="ap" data-t="%.3f"%s %s>%s</g>' % (t, ' data-x="%.3f"' % x if x is not None else '', extra, cuerpo)


def texto(x, y, s, cls, t=None, ancho=None, anchor='start', extra='', d=None):
    """Texto del plano. Con t, se escribe de izquierda a derecha (recorte que crece)."""
    if t is None:
        return '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" %s>%s</text>' % (x, y, cls, anchor, extra, s)
    i = texto.n = getattr(texto, 'n', 0) + 1
    x0 = x if anchor == 'start' else (x - ancho if anchor == 'end' else x - ancho / 2)
    return ('<clipPath id="ct%d"><rect class="esc" data-t="%.3f" data-w="%.1f" %s x="%.1f" y="%.1f" width="0" height="60"/></clipPath>'
            '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" clip-path="url(#ct%d)" %s>%s</text>') % (
                i, t, ancho + 8, 'data-d="%.2f"' % d if d else '', x0 - 4, y - 44, x, y, cls, anchor, i, extra, s)


def llamada(px, py, kx, ky, x2, s, t, ancho):
    """Llamada de plano: punto, línea quebrada, repisa y rótulo."""
    der = x2 > kx
    return (O(px, py, 3.2, 1.2, fill=INK, t=t) + L(px, py, kx, ky, 1.3, t=t + .05, d=.14) + L(kx, ky, x2, ky, 1.3, t=t + .17, d=.2)
            + texto(kx + 5 if der else kx - 5, ky - 8, s, 'rot', t=t + .3, ancho=ancho, anchor='start' if der else 'end'))


def rayado(x, y, w, h, paso=11, **k):
    """Rayado a mano a 45° dentro de un rectángulo."""
    o, xs, i = [], x - h + paso * .6, 0
    while xs < x + w:
        xa, ya, xb, yb = xs, y + h, xs + h, y
        if xa < x: ya -= (x - xa); xa = x
        if xb > x + w: yb += (xb - (x + w)); xb = x + w
        if xb - xa > 3:
            kk = dict(k)
            if 't' in kk and kk['t'] is not None: kk['t'] += .014 * i
            o.append(L(xa + 1, ya - 1, xb - 1, yb + 1, 1.0, .55, **kk)); i += 1
        xs += paso
    return ''.join(o)


def rueda(e, cx, cy, r, t=None, w=1.8, fantasma=False, cf=INK):
    if fantasma:
        return '<circle cx="%.1f" cy="%.1f" r="%.1f" stroke="%s" class="ln" style="--w:1.5" fill="none" stroke-dasharray="4 5"/>' % (cx, cy, r, cf)
    c = P('M%.1f %.1f a%.1f %.1f 0 1 1 -0.1 0 Z' % (cx, cy - r, r, r), w, t=t, d=.22 if t is not None else None, fill=LLANTA)
    ry = '' if r < 7 else (L(cx - r + 2.5, cy, cx + r - 2.5, cy, .9, .8) + L(cx, cy - r + 2.5, cx, cy + r - 2.5, .9, .8))
    dentro = '<g class="rueda" data-e="%s" data-cx="%.1f" data-cy="%.1f" data-r="%.1f">%s</g>' % (e, cx, cy, r, ry) + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, max(1.8, r * .2), INK)
    return c + (dentro if t is None else ap(t + .12, dentro))


def etiqueta(e, ax, ay):
    """Etiqueta colgada: dorada con letra negra (el objeto clave: lo que sale, sale con contrato)."""
    return ('<g transform="translate(%d %d)"><g id="tag%s">%s<path d="M-10 9 h20 l5 6 v30 h-30 v-30 Z" fill="%s" stroke="%s" class="ln" style="--w:1.0"/>'
            '<circle cx="0" cy="16.5" r="2.6" fill="%s"/><text x="0" y="39.5" class="tg" text-anchor="middle">%s</text></g></g>') % (
                ax, ay, e.upper(), '<path d="M0 0 V14" stroke="%s" class="ln" style="--w:1.4" fill="none"/>' % ORO, ORO, ORO2, NEGRO, e.upper())


def equipo(e, fantasma=False, cf=INK):
    """Los tres equipos en alzado sencillo, en coordenadas propias (0,0 = centro del equipo sobre el piso)."""
    o = []

    def M_(dd, w=2.0, t=None, d=None, fill='none'):                # contorno: también va en la silueta punteada
        if fantasma: o.append(P(dd, 1.5, 1, c=cf, dash='5 6'))
        elif fill != 'none' and t is not None:                      # el cuerpo se llena cuando el contorno ya casi cerró
            o.append('<path d="%s" fill="%s" class="ap" data-t="%.3f"/>' % (dd, fill, t + (d or .3) * .75)); o.append(P(dd, w, 1, t=t, d=d))
        else: o.append(P(dd, w, 1, t=t, d=d, fill=fill))

    def D_(dd, w=1.2, op=.9, t=None, d=None):                        # detalle
        if not fantasma: o.append(P(dd, w, op, t=t, d=d))

    if e == 'a':                                                    # torre de andamio con ruedas
        M_('M-48 -22 H48', 2.2); M_('M-40 -22 V-196', 2.6); M_('M40 -22 V-196', 2.6); M_('M-52 -150 H52', 3.0)
        D_('M-52 -156 H52', 1.1, .9, .05, .2); D_('M-40 -66 H40', 1.5, 1, .12, .2); D_('M-40 -110 H40', 1.5, 1, .22, .2)
        D_('M-40 -22 L40 -66', 1.1, .8, .32, .22); D_('M40 -66 L-40 -110', 1.1, .8, .44, .22); D_('M-40 -110 L40 -150', 1.1, .8, .56, .22)
        M_('M-44 -196 H44', 2.2, .66, .2); D_('M-40 -173 H40', 1.3, .9, .76, .18)
        D_('M-40 -22 V-15 M40 -22 V-15', 1.4, 1, .1, .1)
        for i, x in enumerate((-40, 40)):
            o.append(rueda('a', x, -8, 8, fantasma=fantasma, w=1.6, cf=cf))
        if not fantasma: o.append(etiqueta('a', 0, -150))
    elif e == 'b':                                                  # generador sobre remolque
        M_('M-66 -108 H60 q6 0 6 6 V-46 q0 6 -6 6 H-66 q-6 0 -6 -6 V-102 q0 -6 6 -6 Z', 2.4, .25, .6, CUERPO)
        M_('M-78 -34 H70 L96 -25 H104', 2.2, .55, .35)
        D_('M104 -25 a4 4 0 1 1 0.1 0', 1.4, 1, .85, .1); D_('M86 -28 V-9', 1.5, 1, .8, .1)
        for j in range(6):
            D_('M-60 %d H-24' % (-96 + 9 * j), 1.0, .8, .86 + .04 * j, .1)
        D_('M-12 -100 H38 V-52 H-12 Z', 1.3, .9, 1.0, .35); D_('M31 -80 v9', 1.6, 1, 1.25, .06)
        D_('M17 -93 l-11 19 h11 l-9 18', 1.7, 1, 1.18, .25)
        M_('M-46 -108 V-124 h13', 1.8, 1.05, .15); M_('M0 -108 q0 -12 10 -12 q10 0 10 12', 1.6, 1.1, .15)
        o.append(rueda('b', -12, -17, 17, None if fantasma else .7, fantasma=fantasma, cf=cf)); o.append(rueda('b', 86, -5, 5, None if fantasma else .88, fantasma=fantasma, w=1.3, cf=cf))
        if not fantasma: o.append(etiqueta('b', 55, -108))
    else:                                                           # compresora portátil
        M_('M-43 -78 H35 a23 23 0 0 1 0 46 H-43 a23 23 0 0 1 0 -46 Z', 2.4, .75, .6, CUERPO)
        D_('M-42 -77 q9 22 0 44', 1.0, .7, 1.25, .12); D_('M34 -77 q9 22 0 44', 1.0, .7, 1.3, .12)
        M_('M-44 -78 V-106 H-6 V-78', 2.0, 1.15, .3); M_('M4 -78 V-98 H28 V-78', 1.8, 1.3, .25)
        for j in range(4):
            D_('M-38 %d H-12' % (-100 + 6 * j), 1.0, .8, 1.42 + .03 * j, .08)
        D_('M9 -93 H23 M9 -87 H23', 1.0, .8, 1.5, .1); D_('M-6 -90 H4', 1.6, 1, 1.45, .06)
        D_('M44 -76 V-84', 1.4, 1, 1.5, .05); D_('M44 -84 a7 7 0 1 1 -0.1 0 M44 -91 l4 -4', 1.3, 1, 1.55, .2)
        M_('M56 -47 L88 -38 a4 4 0 1 1 0.1 0', 2.0, 1.32, .22); M_('M40 -33 V-3 M32 -1 H48', 1.8, 1.4, .15)
        D_('M-64 -52 q-22 6 -18 30 q2 17 20 15', 1.4, .9, 1.6, .3)
        o.append(rueda('c', -22, -14, 14, None if fantasma else 1.2, fantasma=fantasma, cf=cf))
    return ''.join(o)


def tabla():
    """El cuadro vacío está desde el primer cuadro; las barras, los contratos y las celdas blancas llegan después."""
    o = ['<rect x="%d" y="%d" width="%d" height="%d" fill="#1C1C1C"/>' % (TX0, TY0, TX1 - TX0, RY0 - TY0), R(TX0, TY0, TX1 - TX0, TB - TY0, 1.3, .55)]
    o += [L(TX0, y, TX1, y, 1.0, .38) for y in RY]
    o += [L(CX0 + CW * k, TY0, CX0 + CW * k, TB, 1.0, .3) for k in range(6)]
    o.append(texto(150, TY0 + 29, 'Equipo', 'th'))
    o += [texto(CX0 + CW * k + CW / 2, TY0 + 29, 'P%d' % (k + 1), 'th2', anchor='middle') for k in range(6)]
    for i in range(3):
        o.append(O(124, RY[i] + 31, 16, 1.5) + texto(124, RY[i] + 37.5, LET[i], 'bl', anchor='middle') + texto(150, RY[i] + 39.5, NOM[i], 'tn'))
    o.append('<g id="cota">%s</g>' % (L(CX0, TY0 - 26, CX0, TY0 - 6, 1.0, .8) + L(CX0 + CW, TY0 - 26, CX0 + CW, TY0 - 6, 1.0, .8) + L(CX0, TY0 - 18, CX0 + CW, TY0 - 18, 1.2)
             + L(CX0 - 5, TY0 - 13, CX0 + 5, TY0 - 23, 1.7) + L(CX0 + CW - 5, TY0 - 13, CX0 + CW + 5, TY0 - 23, 1.7) + texto(CX0 - 13, TY0 - 10, 'Periodo', 'tn', anchor='end')))
    # ---- barras (cobro a mano) y huecos
    for i in range(3):
        for k in range(5):
            x, y = CX0 + CW * k, RY[i] + 11
            tf = T['fil'] + T['paso'] * k + .07 * i
            if (i, k) in HUECOS:
                th = T['hue'] + .2 * HUECOS.index((i, k))
                o.append(ap(th, R(x, y, CW, BH, 1.7, dash='1.5 7') + texto(x + CW / 2, y + 30, '?', 'q', anchor='middle'), x=tf))
            else:
                tb = T['bar'] + .3 * i + .13 * k
                o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#2C2C2C" class="ap" data-t="%.3f"/>' % (x, y, CW, BH, tb + .06) + R(x, y, CW, BH, 1.8, t=tb, d=.16) + rayado(x, y, CW, BH, t=tb + .1, d=.09))
    # ---- contratos: una hoja de oro por equipo, con su llamada (la repisa subraya el nombre). Aquí entra el color.
    o.append(texto(373, TY0 + 29, 'Contrato', 'th oro', t=T['con'] + .1, ancho=114, anchor='end'))
    for i in range(3):
        t, y0 = T['con'] + .33 * i, RY[i] + 5
        hoja_d = 'M316 %d H356 L366 %d V%d H316 Z' % (y0, y0 + 10, y0 + 52)
        o.append(P(hoja_d, 2.2, c=ORO, t=t, d=.26))                                                          # se traza en dorado…
        o.append(ap(t + .18, '<path d="%s" fill="%s"/><path d="M356 %d L366 %d H356 Z" fill="%s"/>' % (hoja_d, ORO, y0, y0 + 10, ORO2)))   # …y se llena
        o.append(L(322, y0 + 12, 344, y0 + 12, 2.2, c=NEGRO, t=t + .3, d=.07))
        o += [L(322, y0 + 20 + 7 * j, 360 - 6 * (j == 2), y0 + 20 + 7 * j, 1.1, .9, c=NEGRO, t=t + .36 + .05 * j, d=.06) for j in range(3)]
        o.append(P('M323 %d q4 -9 8 -1 q3 7 7 -2 q3 -6 6 1 q2 3 6 -2' % (y0 + 45), 1.4, c=NEGRO, t=t + .5, d=.2))
        o.append(L(316, RY[i] + 49, 150, RY[i] + 49, 1.3, .95, c=ORO, t=t + .56, d=.22))
        o.append(P('M366 %d H381 m-6 -4 l6 4 l-6 4' % (RY[i] + 31), 1.8, c=ORO, t=t + .7, d=.16))
    # ---- celdas blancas: cada periodo factura solo
    T6 = {2: T['per6'] + .12, 1: T['cruzaB'] + .34, 0: T['cruzaA'] + .26}
    for k in range(6):
        for i in range(3):
            x, y = CX0 + CW * k, RY[i] + 11
            tf = T['fil'] + T['paso'] * k + .07 * i if k < 5 else T6[i]
            o.append('<clipPath id="cf%d%d"><rect class="esc" data-t="%.3f" data-w="%d" data-d=".15" x="%d" y="%d" width="0" height="%d"/></clipPath>'
                     '<g clip-path="url(#cf%d%d)">%s</g>%s' % (i, k, tf, CW + 6, x - 3, y - 3, BH + 6, i, k, R(x, y, CW, BH, 3.2, c=NEGRO, fill=JADE),
                                                               P('M%d %d l8 9 l16 -19' % (x + 29, y + 21), 3.0, c=MARFIL, t=tf + .09, d=.13)))
    # ---- cursor del periodo y leyendas
    o.append('<g id="cursor" opacity="0">%s<path d="M-7 %d h14 l-7 11 Z" fill="%s"/></g>' % (L(0, TY0 - 4, 0, TB + 8, 1.6, 1, c=JADEB, dash='7 6'), TY0 - 15, JADEB))
    ly = TB + 16
    o.append('<g id="ley1">%s%s%s%s%s</g>' % (
        R(CX0, ly, 36, 22, 1.5, t=T['ley'], d=.15), rayado(CX0, ly, 36, 22, paso=9, t=T['ley'] + .1, d=.08), texto(CX0 + 46, ly + 20, 'Cobrado a mano', 'lg', t=T['ley'] + .12, ancho=216),
        ap(T['ley'] + .3, R(CX0 + 290, ly, 36, 22, 1.5, dash='1.5 6') + texto(CX0 + 308, ly + 19, '?', 'q2', anchor='middle')), texto(CX0 + 336, ly + 20, 'Sin cobrar', 'lg', t=T['ley'] + .38, ancho=130)))
    o.append('<g id="ley2">%s%s%s</g>' % (ap(T['ley2'], R(CX0, ly, 36, 22, 1.5, c=JADE, fill=JADE)), P('M%d %d l5 6 l10 -12' % (CX0 + 10, ly + 12), 2.4, c=MARFIL, t=T['ley2'] + .1, d=.12),
                                          texto(CX0 + 46, ly + 20, 'Facturado por contrato', 'lg jd', t=T['ley2'] + .12, ancho=294)))
    return '<g id="tabla">%s</g>' % ''.join(o)


def patio_fondo():
    s = [L(84, G, 1500, G, 3), P('M84 %d l-7 -11 l-9 22 l-7 -11 h-12' % G, 2.0), L(900, G + 15, 1500, G + 15, 1.0, .5, dash='14 10')]
    s.append(texto(100, G + 42, 'Patio', 'rot')); s.append(texto(905, G + 48, 'Calle', 'rot'))
    for x0 in (196, 338, 536, 724):
        s.append(''.join(L(x0 + 9 * j, G + 5, x0 + 9 * j - 9, G + 15, 1.0, .5) for j in range(4)))
    # caseta de oficina
    bx0, bx1, bh = 112, 198, 138
    s.append(P('M%d %d V%d H%d V%d' % (bx0, G, G - bh, bx1, G), 2.4, fill=CUERPO))
    s.append(L(bx0 - 10, G - bh, bx1 + 10, G - bh, 3, over=3)); s.append(L(bx0 - 6, G - bh - 8, bx1 + 6, G - bh - 8, 1.1))
    s.append(P('M%d %d V%d h26 V%d' % (bx0 + 9, G, G - 86, G), 1.6)); s.append(O(bx0 + 30, G - 44, 2, 1.0, fill=INK))
    s.append(R(bx0 + 44, G - 104, 34, 42, 1.6)); s.append(L(bx0 + 61, G - 104, bx0 + 61, G - 62, 1.0, .8)); s.append(L(bx0 + 44, G - 83, bx0 + 78, G - 83, 1.0, .8))
    s.append(texto(155, G - bh - 20, 'Oficina', 'rot', anchor='middle'))
    # barda de malla
    fx0, fx1, fh = bx1, 795, 118
    malla = ''.join(L(x, G, x + fh, G - fh, .8, .17) + L(x + fh, G, x, G - fh, .8, .17) for x in range(fx0 - fh, fx1 + 4, 17))
    s.append('<clipPath id="cmalla"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath><g clip-path="url(#cmalla)">%s</g>' % (fx0, G - fh + 7, fx1 - fx0, fh - 7, malla))
    s.append(L(fx0, G - fh, fx1, G - fh, 2.0)); s.append(L(fx0, G - fh + 7, fx1, G - fh + 7, 1.0, .8))
    for k in range(1, 8):
        x = fx0 + (fx1 - fx0) * k / 8.0
        s.append(L(x, G, x, G - fh - 6, 1.3, .8))
    # llamadas de los equipos (pertenecen al lugar: se quedan cuando el equipo sale)
    s.append(llamada(300, G - 152, 330, G - 216, 447, 'Andamio', .7, 114))
    s.append(llamada(462, G - 104, 488, G - 152, 634, 'Generador', 1.2, 142))
    s.append(llamada(662, G - 103, 727, G - 190, 562, 'Compresora', 1.35, 160))
    return '<g id="patio">%s</g>' % ''.join(s)


def porton():
    gh = 190
    s = [R(795, G - gh, 10, gh, 2.2, fill=CUERPO), R(867, G - gh, 10, gh, 2.2, fill=CUERPO), R(783, G - gh - 14, 106, 14, 2.2, fill=CUERPO),
         L(789, G, 811, G, 4.5), L(861, G, 883, G, 4.5), L(PX, G - gh - 14, PX, G - gh - 30, 1.6), O(PX, G - gh - 50, 20, 2.0, fill=CUERPO)]
    pl = R(805, G - 62, 63, 7, 1.6, fill=CUERPO) + ''.join(L(x, G - 62, x + 6, G - 55, 1.0, .9) for x in range(816, 862, 11)) + R(785, G - 64, 12, 11, 1.4, fill=CUERPO)
    s.append('<g id="pluma">%s</g>' % pl); s.append(O(806, G - 58, 5, 1.6, fill=INK))
    # palomita del portón: disco blanco, palomita negra (dos veces: una por cada equipo que cruza)
    s.append('<circle id="palF" cx="%.1f" cy="%d" r="0" fill="%s"/>' % (PX, G - gh - 50, ORO))
    for n, tc in enumerate((T['cruzaB'], T['cruzaA'])):
        s.append(P('M%.1f %d l7 8 l13 -17' % (PX - 10, G - gh - 50), 3.4, c=NEGRO, t=tc + .1, d=.16, x=(T['cruzaA'] - .12) if n == 0 else None))
    s.append(texto(868, G - gh - 43, 'Portón', 'rot', t=.5, ancho=98))
    # línea de proyección del portón al periodo 6
    y0, y1 = G + 9, TY0 - 10
    s.append('<g id="proy"><clipPath id="cpr"><rect class="escy" data-t="%.3f" data-h="%d" data-d=".26" x="%.1f" y="%d" width="40" height="0"/></clipPath>'
             '<g clip-path="url(#cpr)"><path id="proyL" d="M%.1f %d V%d" stroke="%s" class="ln" style="--w:1.9" fill="none" stroke-dasharray="8 6"/>'
             '<path d="M%.1f %d l6 -12 h-12 Z" fill="%s"/></g><circle id="gota" cx="%.1f" cy="%d" r="5.5" fill="%s" opacity="0"/></g>' % (
                 T['cruzaB'] + .08, y1 - y0 + 14, PX - 20, y0, PX, y0, y1 - 10, ORO, PX, y1, ORO, PX, y0, ORO))
    return '<g id="porton">%s</g>' % ''.join(s)


def detalle():
    """Detalle 01: el escritorio de la oficina, en planta. Devuelve el dibujo, las facturas y los movimientos del lápiz."""
    wx, wy = lambda u: DX + u, lambda v: DY + v
    o = [O(173, G - 83, 31, 1.5, t=T['whip0'] - .2, dash='7 6'),
         L(142, G - 87, DX + DR * math.cos(math.radians(-8)) + 2, DY + DR * math.sin(math.radians(-8)), 1.3, .9, t=T['whip0'] - .1, d=.4)]
    d = ['<rect x="%d" y="%d" width="520" height="520" fill="#0E0E0E"/><rect x="%d" y="%d" width="520" height="260" fill="#222222"/>' % (wx(-260), wy(-260), wx(-260), wy(-128)),
         L(wx(-260), wy(-128), wx(260), wy(-128), 2.6, t=4.0, d=.3), L(wx(-260), wy(132), wx(260), wy(132), 2.6, t=4.05, d=.3), L(wx(-260), wy(141), wx(260), wy(141), 1.0, .8, t=4.12, d=.3)]
    for j in range(7):                                             # la pila de hojas por facturar
        d.append(R(wx(-206 + 2.4 * j), wy(-58 - 2.4 * j), 80, 112, 1.0, 1, c='#3A3A3A', t=4.02 + .035 * j, d=.2, fill=HOJA2 if j < 6 else HOJA))
    d.append(''.join(L(wx(-180), wy(-40 + 13 * j), wx(-126 - 9 * (j % 2)), wy(-40 + 13 * j), .9, 1, c='#B0B0B0', t=4.3 + .03 * j, d=.08) for j in range(6)))
    d.append(O(wx(-168), wy(-100), 17, 1.6, fill=GRIS, t=4.2) + O(wx(-168), wy(-100), 12, 1.0, .8, fill='#151515', t=4.25) + P('M%d %d q14 -2 12 10' % (wx(-152), wy(-106)), 1.4, t=4.3, d=.1))
    d.append(P('M%d %d h62 q4 0 4 4 v34 q0 4 -4 4 h-62 q-4 0 -4 -4 v-34 q0 -4 4 -4 Z' % (wx(128), wy(-120)), 1.6, t=4.22, d=.3, fill=GRIS))
    d.append(R(wx(132), wy(-114), 22, 30, 1.0, .9, t=4.4, d=.12))
    d.append(''.join(R(wx(160 + 11 * a), wy(-114 + 11 * b), 7, 7, .9, .8, t=4.45 + .02 * (a + 3 * b), d=.05) for a in range(3) for b in range(3)))
    # ---- facturas: salen de la pila, se trazan renglón por renglón
    FAC, LAP = [], []
    largo = [(38, 30, 44, 26, 36), (30, 42, 26, 38, 32), (40, 28, 36, 30, 42)]
    for n, (u, v, a) in enumerate(((-52, -4, -2.5), (52, -6, 1.6), (156, -3, -1.2))):
        S = T['fac'][n]; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        g = lambda lx, ly: (wx(u) + lx * ca - ly * sa, wy(v) + lx * sa + ly * ca)

        def mov(t, dur, x1, y1, x2, y2, abs1=None):
            LAP.append([round(t, 3), dur] + [round(q, 1) for q in (abs1 or g(x1, y1)) + g(x2, y2)])
        f = [R(-46, -64, 92, 128, 1.0, c='#3A3A3A', fill=HOJA), texto(-37, -38, 'Factura', 'fa', t=S + .3, ancho=74, d=.26), L(-37, -29, 37, -29, 1.1, 1, c=NEGRO, t=S + .5, d=.1)]
        mov(S, .28, 0, 0, 34, 30, abs1=(wx(-152 + 34), wy(-16 + 30)))                     # la mano toma la hoja de la pila y la acomoda
        mov(S + .3, .26, -37, -40, 36, -40); mov(S + .5, .1, -37, -29, 37, -29)
        for r in range(5):
            y, tr = -15 + 13 * r, S + .62 + .18 * r
            f.append(L(-37, y, -37 + largo[n][r], y, 1.5, c=NEGRO, t=tr, d=.11)); f.append(L(21, y, 37, y, 1.5, c=NEGRO, t=tr + .115, d=.05))
            mov(tr, .11, -37, y, -37 + largo[n][r], y); mov(tr + .115, .05, 21, y, 37, y)
        f.append(L(8, 46, 37, 46, 1.0, 1, c=NEGRO, t=S + 1.43, d=.05) + L(8, 51, 37, 51, 2.6, c=NEGRO, t=S + 1.47, d=.06)); mov(S + 1.43, .1, 8, 49, 37, 49)
        d.append('<g id="fac%d" opacity="0"><g transform="translate(%.1f %.1f) rotate(%.1f)">%s</g></g>' % (n, wx(u), wy(v), a, ''.join(f)))
        FAC.append(dict(t=S, ox=-152 - u, oy=-16 - v))
    # ---- alguien, en planta: silla, hombros y cabeza; el brazo derecho sigue al lápiz
    tubo = lambda idd, dd: ('<path %s d="%s" stroke="%s" stroke-width="22" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' % ('id="%sA"' % idd if idd else '', dd, INK)
                            + '<path %s d="%s" stroke="%s" stroke-width="18.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' % ('id="%sB"' % idd if idd else '', dd, GRIS))
    per = [O(wx(8), wy(244), 92, 2.0), O(wx(8), wy(244), 80, 1.0, .7)]
    per.append(tubo('', 'M%d %d L%d %d L%d %d' % (wx(-50), wy(192), wx(-122), wy(150), wx(-96), wy(86))) + O(wx(-96), wy(86), 11.5, 1.6, fill=GRIS))
    per.append(tubo('br', 'M0 0'))
    per.append('<g id="lapiz"><g transform="rotate(34)"><path d="M0 0 L11 -4.5 H62 V4.5 H11 Z" fill="%s" stroke="%s" class="ln" style="--w:1.5"/>'
               '<path d="M11 -4.5 V4.5 M54 -4.5 V4.5" stroke="%s" class="ln" style="--w:1.1" fill="none"/></g></g>' % ('#151515', INK, INK))
    per.append('<circle id="mano" cx="0" cy="0" r="11.5" stroke="%s" class="ln" style="--w:1.6" fill="%s"/>' % (INK, GRIS))
    per.append(P('M%d %d a76 31 0 1 0 152 0 a76 31 0 1 0 -152 0 Z' % (wx(-68), wy(200)), 2.2, fill=GRIS))
    per.append(O(wx(8), wy(190), 25, 2.2, fill='#454545') + P('M%d %d l6 -8 l6 8' % (wx(2), wy(166)), 1.6))
    d.append(ap(4.05, ''.join(per)))
    o.append('<clipPath id="lupa"><circle cx="%d" cy="%d" r="%d"/></clipPath><g clip-path="url(#lupa)">%s</g>' % (DX, DY, DR, ''.join(d)))
    o.append(P('M%d %d a%d %d 0 1 1 -0.1 0 Z' % (DX, DY - DR, DR, DR), 3, t=T['whip0'] + .25, d=.6))
    o.append(texto(DX - 256, DY + 224, 'Detalle 01', 'rot2', t=4.5, ancho=132) + texto(DX - 256, DY + 252, 'Oficina · facturas a mano', 'mini2', t=4.65, ancho=300))
    return '<g id="detalle">%s</g>' % ''.join(o), FAC, LAP


def cartela():
    kx, ky, kw, tc = 100, 1300, 880, T['car']
    logo = re.sub(r'fill="#[0-9A-Fa-f]{6}"', 'fill="%s"' % BLANCO, re.search(r'<svg[^>]*>(.*)</svg>', open(ASS + 'pdl_linea_claro.svg').read(), re.S).group(1))
    k = ['<clipPath id="cfil"><rect class="esc" data-t="%.3f" data-w="%d" data-d=".55" x="%d" y="%d" width="0" height="14"/></clipPath><rect x="%d" y="%d" width="%d" height="7" fill="%s" clip-path="url(#cfil)"/>' % (
             tc - .05, kw + 4, kx - 2, ky - 12, kx, ky - 9, kw, ORO),
         R(kx, ky, kw, 184, 2.2, t=tc, d=.7), L(kx, ky + 84, kx + kw, ky + 84, 1.6, t=tc + .3, d=.3), L(kx, ky + 134, kx + kw, ky + 134, 1.6, t=tc + .42, d=.3),
         L(kx + 460, ky, kx + 460, ky + 84, 1.2, .9, t=tc + .5, d=.14),
         '<g id="logo" opacity="0"><svg x="%d" y="%d" width="400" height="74.6" viewBox="0 0 750.7 140">%s</svg></g>' % (kx + 22, ky + 5, logo),
         texto(kx + 488, ky + 54, 'Caso de éxito', 'val2', t=tc + .5, ancho=246),
         texto(kx + 24, ky + 119, 'Caso tipo, sin datos de un cliente real', 'val', t=tc + .65, ancho=556, d=.4),
         texto(kx + 24, ky + 169, 'www.stones.mx/blog', 'val', t=tc + .9, ancho=322)]
    return '<g id="cartela">%s</g>' % ''.join(k)


def mundo_svg():
    det, FAC, LAP = detalle()
    o = [tabla(), patio_fondo()]
    for i, e in enumerate('abc'):                                   # siluetas punteadas de lo que ya salió
        tf = {'a': T['saleA'] + .35, 'b': T['saleB'] + .35, 'c': T['sale1'] + .3}[e]
        if e == 'c':                                                # salió sin contrato: silueta gris hasta que su contrato factura; entonces pasa a jade
            o.append(ap(tf, '<g transform="translate(%d %d)" opacity=".62">%s</g>' % (EQX[i], G, equipo(e, True)), x=T['per6'] + .2, extra='id="fanc"'))
            o.append(ap(T['per6'] + .12, '<g transform="translate(%d %d)" opacity=".95">%s</g>' % (EQX[i], G, equipo(e, True, JADEB))))
        else:                                                       # lo que sale con contrato deja su silueta en jade: está en orden
            o.append(ap(tf, '<g transform="translate(%d %d)" opacity=".95">%s</g>' % (EQX[i], G, equipo(e, True, JADEB)), extra='id="fan%s"' % e))
    for i, e in enumerate('abc'):
        o.append('<g id="eq%s"><g transform="translate(%d %d)">%s</g></g>' % (e, EQX[i], G, equipo(e)))
    o.append(porton())
    for i in range(3):                                              # ejes: la misma letra en el patio y en el cuadro
        o.append(L(EQX[i], G + 5, EQX[i], G + 18, 1.0, .8) + O(EQX[i], G + 35, 17, 1.5) + texto(EQX[i], G + 41.5, LET[i], 'bl', anchor='middle'))
    o.append(det); o.append(cartela())
    return ''.join(o), FAC, LAP


def pagina():
    svg, FAC, LAP = mundo_svg()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0B0B0B}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif;font-weight:300;color:#F2F2F2;-webkit-font-smoothing:antialiased}
#papel{position:absolute;inset:0;background:radial-gradient(ellipse 95% 72% at 50% 44%,#212121 0%,#141414 55%,#090909 100%)}
svg{position:absolute;left:0;top:0}
.ln{stroke-width:calc(var(--w)*var(--k,1)*1.25px);stroke-linecap:round;stroke-linejoin:round}
svg text{font-family:Poppins;fill:#F2F2F2}
svg text.oro{fill:#D5B84F;opacity:1}svg text.jd{fill:#1DB888}
.rot{font-size:18px;letter-spacing:.2em;font-weight:400;text-transform:uppercase}.rot2{font-size:18px;letter-spacing:.2em;font-weight:400;text-transform:uppercase}
.mini2{font-size:17px;letter-spacing:.12em;font-weight:400;text-transform:uppercase;opacity:.82}
.bl{font-size:18px;font-weight:500}.th{font-size:24px;font-weight:400;letter-spacing:.02em;opacity:.78}.th2{font-size:24px;font-weight:500;letter-spacing:.02em}
.tn{font-size:24px;font-weight:400;letter-spacing:.02em}.lg{font-size:24px;font-weight:400;letter-spacing:.02em}
.q{font-size:28px;font-weight:500}.q2{font-size:19px;font-weight:500}.fa{font-size:17px;font-weight:500;letter-spacing:.04em;fill:#0B0B0B}
svg text.tg{font-size:21px;font-weight:500;fill:#0B0B0B}
.val{font-size:28px;letter-spacing:.02em;font-weight:400}.val2{font-size:34px;letter-spacing:.02em;font-weight:400}
.h{position:absolute;left:100px;top:392px;font-size:90px;line-height:1.07;letter-spacing:-.037em;visibility:hidden;white-space:nowrap}
.h span.b{display:block}
.h.m{font-size:78px}.h.p{font-size:80px}
.h.ab{top:1270px;font-size:72px}.h.ab3{top:1270px;font-size:70px}
.h em{font-style:normal;display:inline-block;line-height:1.07;padding:0 .12em;margin-top:.07em}
.h em.oro{background:#D5B84F;color:#0B0B0B}.h em.jade{background:#12805E;color:#F4F1E8}
.h .sub{position:relative;display:inline-block}
.h .sub i{position:absolute;left:0;right:.05em;bottom:.02em;height:.05em;background:#F2F2F2;border-radius:.03em}
.h .sub.pt i{height:.075em;border-radius:0;background:radial-gradient(circle at center,#F2F2F2 0 46%,transparent 52%) left center/.17em .075em repeat-x}
.rotulo{position:absolute;left:100px;top:318px;height:48px;padding:0 18px;border:1.5px solid rgba(242,242,242,.85);background:#0B0B0B;font-size:30px;line-height:45px;font-weight:400;letter-spacing:.04em;white-space:nowrap}
#marco{position:absolute;inset:34px;border:1.5px solid rgba(242,242,242,.2)}
'''
    K = dict(SH=[DX + 68, DY + 190], AR=[125, 150], REP=[DX + 60, DY + 70], T=T, CAM=[[a, b, dict(x=p[0], y=p[1], s=p[2]), dict(x=q[0], y=q[1], s=q[2]), e] for a, b, p, q, e in CAM], FAC=FAC, LAP=LAP, G=G, DUR=DUR,
             CX0=CX0, CW=CW, PX=PX, Y0=G + 9, Y1=TY0 - 12)
    js = 'const K=' + json.dumps(K) + ''';
const T=K.T, C=Object.assign({pl:0,cur:K.CX0,curo:0,gy:0,go:0,pd:0}, K.CAM[0][2]);
const E={a:0,b:0,c:0,ao:1,bo:1,co:1}, TG={a:{r:0,s:0},b:{r:0,s:0}}, LZ={x:K.REP[0],y:K.REP[1]};
const $=id=>document.getElementById(id);
const cam=$('cam'), eq={a:$('eqa'),b:$('eqb'),c:$('eqc')}, pluma=$('pluma'), cursor=$('cursor'), lapiz=$('lapiz'), gota=$('gota'), palF=$('palF');
const tag={a:$('tagA'),b:$('tagB')}, brA=$('brA'), brB=$('brB'), mano=$('mano');
const ruedas=[...document.querySelectorAll('.rueda')].map(el=>({el,e:el.dataset.e,cx:+el.dataset.cx,cy:+el.dataset.cy,r:+el.dataset.r}));
K.FAC.forEach((f,i)=>{f.el=$('fac'+i); f.x=f.ox; f.y=f.oy; f.o=0;});
function aplica(){
  cam.setAttribute('transform','translate('+(540-C.x*C.s)+' '+(960-C.y*C.s)+') scale('+C.s+')');
  cam.style.setProperty('--k', Math.pow(C.s,-0.5));
  for(const k of 'abc'){ eq[k].setAttribute('transform','translate('+E[k]+' 0)'); eq[k].setAttribute('opacity',E[k+'o']); }
  ruedas.forEach(r=>r.el.setAttribute('transform','rotate('+(E[r.e]/r.r*57.2958)+' '+r.cx+' '+r.cy+')'));
  pluma.setAttribute('transform','rotate('+(-C.pl)+' 806 '+(K.G-58)+')');
  cursor.setAttribute('transform','translate('+C.cur+' 0)'); cursor.setAttribute('opacity',C.curo);
  for(const k of 'ab'){ tag[k].setAttribute('transform','rotate('+TG[k].r+') scale('+(1.35*TG[k].s)+')'); }
  lapiz.setAttribute('transform','translate('+LZ.x+' '+LZ.y+')');
  { const hx=LZ.x+19.9, hy=LZ.y+13.4, a=K.AR[0], b=K.AR[1], dx=hx-K.SH[0], dy=hy-K.SH[1];
    const dd=Math.max(Math.abs(a-b)+1, Math.min(a+b-1, Math.hypot(dx,dy))), an=Math.atan2(dy,dx)+Math.acos((a*a+dd*dd-b*b)/(2*a*dd));
    const p='M'+K.SH[0]+' '+K.SH[1]+' L'+(K.SH[0]+a*Math.cos(an)).toFixed(1)+' '+(K.SH[1]+a*Math.sin(an)).toFixed(1)+' L'+hx.toFixed(1)+' '+hy.toFixed(1);
    brA.setAttribute('d',p); brB.setAttribute('d',p); mano.setAttribute('cx',hx); mano.setAttribute('cy',hy); }
  K.FAC.forEach(f=>{ f.el.setAttribute('transform','translate('+f.x+' '+f.y+')'); f.el.setAttribute('opacity',f.o); });
  gota.setAttribute('cy',K.Y0+(K.Y1-K.Y0)*C.gy); gota.setAttribute('opacity',C.go);
  palF.setAttribute('r',20*C.pd);
}
const tl=M.tl;
// trazos que se dibujan solos
document.querySelectorAll('.tr').forEach(el=>{
  const Lg=el.getTotalLength(), t=parseFloat(el.dataset.t), d=parseFloat(el.dataset.d||Math.min(.5,Math.max(.12,Lg/900)));
  el.style.strokeDasharray=Lg+' '+(Lg+4); el.style.strokeDashoffset=Lg; el.style.visibility='hidden';
  tl.set(el,{visibility:'visible'},t); tl.to(el,{strokeDashoffset:0,duration:d,ease:'power1.inOut'},t);
  if(el.dataset.x) tl.to(el,{strokeDashoffset:Lg,duration:.12,ease:'power2.in'},parseFloat(el.dataset.x));
});
document.querySelectorAll('.ap').forEach(el=>{ gsap.set(el,{opacity:0}); tl.to(el,{opacity:1,duration:.18,ease:'power2.out'},parseFloat(el.dataset.t));
  if(el.dataset.x) tl.to(el,{opacity:0,duration:.1,ease:'power2.in'},parseFloat(el.dataset.x)); });
document.querySelectorAll('.esc').forEach(el=>{ tl.to(el,{attr:{width:parseFloat(el.dataset.w)},duration:parseFloat(el.dataset.d||.3),ease:'power1.inOut'},parseFloat(el.dataset.t)); });
document.querySelectorAll('.escy').forEach(el=>{ tl.to(el,{attr:{height:parseFloat(el.dataset.h)},duration:parseFloat(el.dataset.d||.4),ease:'power1.inOut'},parseFloat(el.dataset.t)); });
// cámara
K.CAM.forEach(c=>tl.fromTo(C,c[2],Object.assign({duration:c[1]-c[0],ease:c[4],immediateRender:false},c[3]),c[0]));
// pluma del portón
const abre=(t0,t1)=>{ tl.to(C,{pl:82,duration:.34,ease:'back.out(1.6)'},t0); tl.to(C,{pl:0,duration:.55,ease:'bounce.out'},t1); };
abre(T.pl1,3.3); abre(T.pl2,23.7);
// 1 · la compresora sale sin dejar huella
tl.fromTo(E,{c:0},{c:620,duration:1.32,ease:'power1.in',immediateRender:false},T.sale1); tl.set(E,{co:0},T.sale1+1.33);
// 2 · facturas a mano: cada hoja sale de la pila y el lápiz la traza
K.FAC.forEach(f=>{ tl.set(f,{o:1},f.t); tl.to(f,{x:0,y:0,duration:.28,ease:'power2.out'},f.t); });
K.LAP.forEach((m,i)=>{ const p=i?K.LAP[i-1]:null, hueco=p?m[0]-(p[0]+p[1]):.1, sd=Math.max(.02,Math.min(.14,hueco));
  tl.to(LZ,{x:m[2],y:m[3],duration:sd,ease:'power2.inOut'},m[0]-sd); tl.to(LZ,{x:m[4],y:m[5],duration:m[1],ease:'none'},m[0]); });
// 3 · los signos de interrogación laten
tl.to('.q',{opacity:.35,duration:.16,ease:'sine.inOut',yoyo:true,repeat:3,stagger:.06},T.hue+1.15);
tl.to('#fanc',{opacity:.2,duration:.15,ease:'sine.inOut',yoyo:true,repeat:5},T.hue+.6);       // la silueta de lo que salió late con sus huecos
tl.to('#ley1',{opacity:0,duration:.18,ease:'power2.in'},T.dec0); tl.to('#cota',{opacity:0,duration:.15},T.fil-.4);
// 4 · el cursor avanza periodo por periodo
tl.to(C,{curo:1,duration:.15},T.fil-.2);
for(let k=0;k<5;k++) tl.to(C,{cur:K.CX0+K.CW*(k+1),duration:.2,ease:'power2.out'},T.fil+T.paso*k-.04);
tl.to(C,{cur:K.CX0+K.CW*6,duration:.24,ease:'power2.out'},T.per6);
tl.to('#cursor path',{strokeDashoffset:-26,duration:1,ease:'none',repeat:14},T.fil-.2);
tl.to('#ley2',{opacity:0,duration:.18,ease:'power2.in'},T.sube0-.1);
tl.to(C,{curo:0,duration:.25},T.per6+.5);
// el rótulo «Caso tipo · ilustrativo» acompaña siempre al titular (arriba o abajo)
// (primero aparece el nuevo y después se va el anterior: siempre hay uno entero a la vista)
tl.to('#rotB',{opacity:1,duration:.2},T.baja0+.12); tl.to('#rotA',{opacity:0,duration:.2},T.baja0+.36);
tl.to('#rotA',{opacity:1,duration:.2},T.sube0+.12); tl.to('#rotB',{opacity:0,duration:.2},T.sube0+.36);
// 5 y 6 · lo que sale lleva etiqueta; el portón marca palomita y la marca baja al cuadro
const cuelga=(k,t,t0,d)=>{ tl.to(TG[k],{s:1,duration:.22,ease:'back.out(2.2)'},t); tl.fromTo(TG[k],{r:-42},{r:0,duration:.5,ease:'back.out(3.2)',immediateRender:false},t);
  tl.to(TG[k],{r:26,duration:.4,ease:'power2.out'},t0+.06); tl.to(TG[k],{r:9,duration:d-.5,ease:'sine.inOut'},t0+.47); };
cuelga('b',T.tagB,T.saleB,T.durB); cuelga('a',T.tagA,T.saleA,T.durA);
tl.fromTo(E,{b:0},{b:760,duration:T.durB,ease:'power1.in',immediateRender:false},T.saleB); tl.set(E,{bo:0},T.saleB+T.durB+.02);
tl.fromTo(E,{a:0},{a:880,duration:T.durA,ease:'power1.in',immediateRender:false},T.saleA); tl.set(E,{ao:0},T.saleA+T.durA+.02);
[T.cruzaB,T.cruzaA].forEach((t,i)=>{
  if(i===0) tl.to(C,{pd:1,duration:.26,ease:'back.out(2.4)'},t+.02); else { tl.to(C,{pd:1.32,duration:.1,ease:'power2.out'},t+.02); tl.to(C,{pd:1,duration:.3,ease:'power3.out'},t+.12); }
  tl.set(C,{go:1,gy:0},t+.06); tl.to(C,{gy:1,duration:.24,ease:'power1.in'},t+.06); tl.to(C,{go:0,duration:.08},t+.3);
});
tl.to('#proyL',{strokeDashoffset:-28,duration:.9,ease:'none',repeat:8},T.cruzaB+.1);
tl.to('#logo',{opacity:1,duration:.3},T.car+.3);
// titulares (fijos a la pantalla)
const f1=M.porPalabra('#t1',0.10); M.quieto('#t1',f1+0.05,T.whip0-.05); M.corta('#t1',T.whip0+.03);
M.tinta('#t2',T.whip1-.08,{espera:.12,cada:.08}); M.quieto('#t2',T.whip1+.9,T.baja0-.2); M.sale('#t2',T.baja0+.04,{dur:.16});
M.tinta('#t3',T.baja1-.1,{espera:.12,cada:.09}); M.quieto('#t3',T.baja1+.8,T.dec0-.2); M.sale('#t3',T.dec0+.02,{dur:.16});
M.linea('#t4a',T.dec0+.35,{dur:.2}); M.linea('#t4b',T.con+.1,{dur:.2}); M.linea('#t4c',T.fil+.05,{dur:.2}); M.quieto('#t4',T.fil+.4,T.sube0-.2); M.sale('#t4',T.sube0,{dur:.16});
M.tinta('#t5',T.sube1-.1,{espera:.1,cada:.07}); M.quieto('#t5',T.sube1+.8,T.abre1); M.sale('#t5',T.abre1+.15,{dur:.16});
M.linea('#t6a',T.abre1+.55,{dur:.2}); M.linea('#t6b',T.cruzaA+.24,{dur:.2}); M.quieto('#t6',T.cruzaA+.5,K.DUR);
const raya=(sel,t,d)=>tl.fromTo(sel,{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0% 0 0)',duration:d||.28,ease:'power2.out'},t);
raya('#t1 .sub i',.52); raya('#t2 .sub i',T.whip1+.85); raya('#t3 .sub i',T.baja1+.72,.4);
raya('#t4c em',T.fil+.1,.24); raya('#t5 em',T.sube1+.3,.24);
M.listo(K.DUR);
window.setT = t => { M.tl.time(Math.max(0, t), false); aplica(); };
window.setT(0);
'''
    rej = ('<pattern id="r40" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="%s" stroke-width="1" opacity=".055"/></pattern>'
           '<pattern id="r200" width="200" height="200" patternUnits="userSpaceOnUse"><path d="M200 0H0V200" fill="none" stroke="%s" stroke-width="1.4" opacity=".1"/></pattern>' % (INK, INK))
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body><div id="papel"></div>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + rej + '</defs><g id="cam">'
         '<rect x="-1600" y="-600" width="3800" height="3400" fill="url(#r40)"/><rect x="-1600" y="-600" width="3800" height="3400" fill="url(#r200)"/>' + svg + '</g></svg>'
         '<div id="marco"></div><div class="rotulo" id="rotA">Caso tipo · ilustrativo</div><div class="rotulo" id="rotB" style="top:1196px;opacity:0">Caso tipo · ilustrativo</div>'
         '<div class="h" id="t1">Rentaba equipo.<br>Cobraba <span class="sub">a mano.<i></i></span></div>'
         '<div class="h m" id="t2">Cada mes, alguien<br>armaba las facturas<br><span class="sub">una por una.<i></i></span></div>'
         '<div class="h ab" id="t3">Equipo fuera sin contrato.<br>Periodos <span class="sub pt">sin cobrar.<i></i></span></div>'
         '<div class="h ab3" id="t4" style="visibility:visible"><span class="b" id="t4a">La decisión:</span><span class="b" id="t4b">que cada contrato</span><span class="b" id="t4c"><em class="jade">facture solo,</em> cada periodo.</span></div>'
         '<div class="h p" id="t5">Lo que sale del patio,<br>sale <em class="oro">con contrato.</em></div>'
         '<div class="h" id="t6" style="visibility:visible"><span class="b" id="t6a">Lo que se renta,</span><span class="b" id="t6b"><em class="oro">se cobra.</em></span></div>'
         '<script>' + open(GSAP).read() + '</script><script>' + open(LETRA).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'plano.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


def muestras(t):
    """Desenfoque de movimiento en los barridos de cámara."""
    if T['whip0'] + .06 <= t < T['whip1'] - .05: return 16
    if T['baja0'] + .06 <= t < T['baja1'] - .05: return 12
    if T['dec0'] + .08 <= t < T['dec1'] - .06 or T['sube0'] + .08 <= t < T['sube1'] - .06: return 8
    if T['abre0'] + .15 <= t < T['abre1'] - .12: return 6
    return 1


def filma(html, salida=None, cuadros=None, carpeta=None):
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=2.0)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--no-first-run', '--disable-default-apps'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        errores = []
        pg.on('pageerror', lambda e: errores.append(str(e))); pg.on('console', lambda m: errores.append(m.text) if m.type == 'error' else None)
        pg.goto('file://' + html); pg.wait_for_timeout(600); pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
        if errores: print('ERRORES JS:', errores[:5])

        def foto(t):
            pg.evaluate('setT(%f)' % t)
            return cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=93), np.uint8), cv2.IMREAD_COLOR)

        def cuadro(n):
            t = n / FPS; k = muestras(t)
            if k == 1:
                im = foto(t)
            else:
                acc = np.zeros((H, W, 3), np.float32)
                for j in range(k):
                    cv2.accumulate(foto(t + (j + .5) / k * 0.6 / FPS), acc)
                im = cv2.convertScaleAbs(acc, alpha=1.0 / k)
                im = cv2.GaussianBlur(im, (0, 0), sigmaX=1.2, sigmaY=1.2)                              # funde las muestras del barrido
            return ac.grano(im, n)
        if cuadros and carpeta is None:                                # cuadros en memoria (portada)
            ims = [cuadro(int(round(t * FPS))) for t in sorted(cuadros)]; b.close(); return ims
        if cuadros:
            os.makedirs(carpeta, exist_ok=True); rutas = []
            for t in sorted(cuadros):
                r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, cuadro(int(round(t * FPS))), [cv2.IMWRITE_JPEG_QUALITY, 90]); rutas.append(r)
            b.close(); return rutas
        t0 = time.time(); tmp = salida[:-4] + '.tmp.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17',
                               '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        N = int(round(DUR * FPS))
        for n in range(N):
            ff.stdin.write(cv2.cvtColor(cuadro(n), cv2.COLOR_BGR2RGB).tobytes())
            if n % 60 == 0: print('cuadro %d/%d · %.0f s' % (n, N, time.time() - t0), flush=True)
        ff.stdin.close(); rc = ff.wait(); b.close()
        if rc == 0: os.replace(tmp, salida)
        print('filmado rc=%d en %.0f s' % (rc, time.time() - t0), flush=True)


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = filma(html, cuadros=ts, carpeta=os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6)), alto=int(os.environ.get('ALTO', 640))))
    elif sys.argv[1] == 'portada':                                    # portada en blanco y negro: arranque con el primer titular completo
        im = filma(html, cuadros=[float(sys.argv[2]) if len(sys.argv) > 2 else 1.98])[0].astype(np.int16)
        croma = np.max(im, axis=2) - np.min(im, axis=2)
        print('portada · diferencia máxima entre canales: %d (media %.3f)' % (croma.max(), croma.mean()))
        assert croma.max() <= 6, 'la portada tiene color'
        gris = cv2.cvtColor(cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)      # canales idénticos: cero color
        cv2.imwrite(os.path.join(AQUI, 'portada 9x16.jpg'), gris, [cv2.IMWRITE_JPEG_QUALITY, 95])
        cv2.imwrite(os.path.join(AQUI, 'portada 4x5.jpg'), gris[285:1635], [cv2.IMWRITE_JPEG_QUALITY, 95])
        print('portada 9x16.jpg', gris.shape, '· portada 4x5.jpg', gris[285:1635].shape)
    else:
        final = os.path.join(AQUI, 'PUNTA DE LANZA - Caso tipo renta de equipo - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'PUNTA DE LANZA - Caso tipo renta de equipo - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final, flush=True)
