"""«¿Cuánto tarda implementar Odoo?» · PUNTA DE LANZA · Preguntas frecuentes · reel en PLANO A LÍNEA · 25.5 s · 1080×1920.
Plano de vía en alzado: tres tramos unidos por dos túneles (línea oculta punteada), nueve estaciones (las fases de STEP BY STEP)
y un tren a línea. Papel negro y tinta blanca hasta el segundo 16 (la portada es blanco y negro; fichas blancas con letra negra).
El color llega con la decisión a tiempo: jade para lo resuelto (señales, vía recorrida, banderas, casetas, locomotora) y
dorado para lo más importante («Go Live», el remate, el filete de la cartela).   python3 reel.py portada  saca las portadas.

GUION
  0.00–3.00  ESTACIÓN 01. El tren, parado; la vía se traza hacia adelante, llega la primera señal.   «¿Cuánto tarda / implementar Odoo?»
  3.00–8.25  La cámara recorre la vía: tramo 1, túnel, tramo 2, túnel, tramo 3; cada estación se dibuja con número y nombre.
             «El recorrido / es el mismo: / nueve estaciones.»   Abre a la lámina completa.
  8.25–12.0  De vuelta al tren: se enganchan los vagones «MÓDULOS» e «INFORMACIÓN»; la cota «Carga» crece.
             «Cambia cuánta / carga llevas: / módulos / e información.»
  12.0–16.0  El tren avanza y se detiene ante la señal en alto. Detalle ampliado de la señal («Decisión pendiente») y un reloj que corre.
             «Y cuánto esperas / en cada señal.»
  16.0–20.4  Se abren todas las señales (disco blanco con palomita); el tren recorre las estaciones de corrido hasta «Go Live».
             «Con decisiones a tiempo, / el tren no se detiene.»
  20.4–25.5  «La fecha no la pone / el software.»  «La ponen las decisiones.»  Cartela: PUNTA DE LANZA · Preguntas frecuentes · www.stones.mx/blog
Sonido: sale mudo (la música la elige Raúl).

  python3 reel.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel.py film                             video 9:16 y 4:5
"""
import os, sys, math, json, random, re, subprocess, time
import numpy as np, cv2
sys.path.insert(0, '/home/claude/animaciones/movimiento')
from camara import Acabado, hoja, FPS

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, DUR = 1080, 1920, 25.5
INK, PAPEL, SOL, NEGRO = '#F3F2EE', '#0C0C0C', '#171717', '#0B0B0B'
JADE, JADEB, JADES, ORO, MARFIL = '#12805E', '#1DB888', '#0E6A4E', '#D5B84F', '#F4F1E8'      # el color llega con la decisión a tiempo (16.0 s): jade = lo resuelto, dorado = lo más importante
ASS = '/home/claude/animaciones/assets/'
GSAP = '/home/claude/animaciones/movimiento/node_modules/gsap/dist/gsap.min.js'
LETRA = '/home/claude/animaciones/movimiento/letra.js'
rnd = random.Random(7)

# ---------- geometría de la vía ----------
Y1, Y2, Y3 = 700, 1040, 1380                       # riel de cada tramo
XR, XL = 1000, 80                                  # bocas de túnel (derecha, izquierda)
VV = (Y2 - Y1) - 140                               # tramo vertical del túnel
LT = 40 + math.pi * 70 + VV                        # largo del túnel (20 + cuarto de círculo + VV + cuarto + 20)
P1 = float(XR); P2 = P1 + LT; P3 = P2 + (XR - XL); P4 = P3 + LT       # posición a lo largo de la ruta
YS = (Y1, Y2, Y3)
p_de = lambda f, x: x if f == 0 else (P2 + XR - x if f == 1 else P4 + x - XL)
PA, PB, PGO = 330.0, 422.0, P4 + (630 - XL)        # frente del tren: en la estación 01, ante la señal, en «Go Live»
EST = [(0, 250), (0, 550), (0, 850), (1, 850), (1, 550), (1, 250), (2, 250), (2, 550), (2, 850)]
FASES = [('Arranque', 'de proyecto'), ('Tiempo de', 'preparación'), ('Primera sesión', '«Kick Off»'), ('Creación de', 'base de datos'), ('Pasos siguientes',),
         ('Sesiones de', 'implementación'), ('Validación de fases',), ('Go Live',), ('Soporte continuo',)]
SEN = [(0, 440), (0, 740), (1, 960), (1, 660), (1, 360), (2, 140), (2, 440), (2, 740)]      # una señal antes de cada estación (02 a 09)

# ---------- tiempos ----------
T = dict(b2=3.0, s2=3.75, t2=3.7, w0=7.25, w1=8.0, ola=7.55, t2x=8.1, b3=8.25, s4=9.0, t3=8.95, a0=9.05, a1=9.75, b0=9.95, b1=10.65, cotax=11.7, t3x=11.95,
         av0=12.0, av1=12.9, t4=12.3, lup=13.0, rel=13.3, rel0=13.9, t4x=16.05, open=16.0, t5=16.2, c0=16.25, c1=18.25, sal=16.4, lupx=16.55, t5c=16.95,
         go=20.4, t5x=20.35, t6=20.75, t6c=22.0, car=22.5, fin_trazo=7.2)
HK = [(0.2, 345.0), (1.05, 440.0), (1.6, 456.0), (3.0, 600.0), (3.7, P1), (4.0, P2), (5.4, P3), (5.7, P4), (7.2, P4 + 1040)]   # cabeza del trazo: (segundo, posición)
LUPA_S, LUPA_R, LR = (374, Y1 - 217), (142, Y1 - 217), 75      # detalle de la señal, reloj


def at(t=None, d=None, x=None, cls='', p=None, o=0.0, modo='tr'):
    """Atributos de animación: t = cuándo se traza (o p = al pasar la cabeza del trazo por esa posición, más o segundos), d = cuánto tarda, x = cuándo se borra."""
    anim = t is not None or p is not None
    s = ' class="ln%s%s"' % ((' ' + modo) if anim else '', (' ' + cls) if cls else '')
    if t is not None: s += ' data-t="%.3f"' % t
    if p is not None: s += ' data-p="%.1f" data-o="%.3f"' % (p, o)
    if d is not None: s += ' data-d="%.3f"' % d
    if x is not None: s += ' data-x="%.3f"' % x
    return s


def L(x1, y1, x2, y2, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, dash=None, over=0.0, p=None, o=0.0, modo='tr'):
    """Línea con pulso de mano: un arco apenas perceptible y, si se pide, las puntas pasadas como en un croquis."""
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1.0
    if over:
        a, b = over * rnd.uniform(.5, 1.2), over * rnd.uniform(.5, 1.2)
        x1, y1, x2, y2 = x1 - dx / n * a, y1 - dy / n * a, x2 + dx / n * b, y2 + dy / n * b
    j = min(1.5, n * 0.004) * rnd.uniform(-1, 1)
    mx, my = (x1 + x2) / 2 - dy / n * j, (y1 + y2) / 2 + dx / n * j
    return '<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="none"%s%s/>' % (
        x1, y1, mx, my, x2, y2, c, w, op, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x, p=p, o=o, modo=modo))


def P(dd, w=2.0, op=1.0, c=INK, t=None, d=None, x=None, fill='none', dash=None, p=None, o=0.0, modo='tr', extra=''):
    return '<path d="%s" stroke="%s" style="--w:%.2f" opacity="%.2f" fill="%s"%s%s %s/>' % (dd, c, w, op, fill, ' stroke-dasharray="%s"' % dash if dash else '', at(t, d, x, p=p, o=o, modo=modo), extra)


circ = lambda cx, cy, r: 'M%.1f %.1f a%.1f %.1f 0 1 1 -0.1 0 Z' % (cx, cy - r, r, r)


def texto(x, y, s, cls, t=None, ancho=None, anchor='start', extra='', p=None, o=0.0, alto=60):
    """Texto del plano. Con t (o p), se escribe de izquierda a derecha (recorte que crece)."""
    if t is None and p is None:
        return '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" %s>%s</text>' % (x, y, cls, anchor, extra, s)
    i = texto.n = getattr(texto, 'n', 0) + 1
    x0 = x if anchor == 'start' else (x - ancho if anchor == 'end' else x - ancho / 2)
    cu = ('data-t="%.3f"' % t) if t is not None else ('data-p="%.1f" data-o="%.3f"' % (p, o))
    return ('<clipPath id="ct%d"><rect class="esc" %s data-w="%.1f" x="%.1f" y="%.1f" width="0" height="%d"/></clipPath>'
            '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s" clip-path="url(#ct%d)" %s>%s</text>') % (i, cu, ancho + 8, x0 - 4, y - alto * .74, alto, x, y, cls, anchor, i, extra, s)


# ---------- el tren ----------
def rueda(cx, r, rayos=3):
    s = '<circle cx="%g" cy="%g" r="%g" fill="%s" stroke="%s" class="ln" style="--w:1.8"/>' % (cx, -r, r, SOL, INK)
    for k in range(rayos):
        a = math.pi * k / rayos
        s += '<path d="M%.1f %.1f L%.1f %.1f" stroke="%s" class="ln" style="--w:.9" opacity=".8"/>' % (cx - r * math.cos(a), -r - r * math.sin(a), cx + r * math.cos(a), -r + r * math.sin(a), INK)
    s += '<circle cx="%g" cy="%g" r="%.1f" fill="%s"/>' % (cx, -r, max(1.6, r * .18), INK)
    return '<g class="rd" data-cx="%g" data-r="%g">%s</g>' % (cx, r, s)


def loco(pre):
    b = [P('M-110 -22 H-4', 2.2)]
    b.append(P('M-76 -26 V-50 H-16 Q-5 -50 -5 -38 V-26 Z', 2.2, fill=SOL, extra='data-lj="1"'))                # caldera
    b.append(P('M-34 -50 V-26 M-58 -50 V-26 M-12 -48 V-27', 1.0, .6))
    b.append(P('M-27 -50 L-29 -66 H-15 L-17 -50', 2.0, fill=SOL)); b.append(P('M-31.5 -67 H-12.5', 2.8))    # chimenea
    b.append(P('M-53 -50 a7.5 7.5 0 0 1 15 0', 1.8, fill=SOL, extra='data-lj="1"'))                            # domo
    b.append(P('M-110 -22 V-62 H-76 V-22', 2.2, fill=SOL, extra='data-lj="1"')); b.append(P('M-115 -62 Q-93 -69 -71 -62', 2.8))   # cabina
    b.append(P('M-104 -56 h18 v14 h-18 Z', 1.4)); b.append(P('M-76 -22 H-110', 1.2, .7))
    b.append(P('M-4 -22 L9 -1 H-6 V-22 Z', 1.8, fill=SOL)); b.append(P('M-1 -15 L4 -1 M-5 -10 L-1 -1', 1.0, .7))   # quitapiedras
    b.append('<circle cx="-2" cy="-41" r="3.4" fill="%s" stroke="%s" class="ln" style="--w:1.4"/>' % (INK, INK))  # faro
    b.append(rueda(-18, 7) + rueda(-50, 13, 4) + rueda(-80, 13, 4) + rueda(-102, 7))
    b.append(P('M-38 -20 h16 v10 h-16 Z', 1.6, fill=SOL))                                                    # cilindro
    b.append('<path id="%s_bi" stroke="%s" class="ln" style="--w:2.6" fill="none" d="M-50 -7 L-80 -7"/>' % (pre, INK))
    return ''.join(b)


def vagon(nombre, carga, espejo, chispa=None):
    b = [P('M-104 -14 H0', 2.0), P('M0 -12 h8', 2.4), '<circle cx="8" cy="-12" r="1.8" fill="%s"/>' % INK]
    if carga == 'cajas':                                                                                      # módulos: bloques apilados
        for (x, y) in ((-93, -54), (-67, -54), (-41, -54), (-80, -70), (-54, -70)):
            b.append(P('M%d %d h22 v16 h-22 Z' % (x, y), 1.5, fill=SOL)); b.append(P('M%d %d h10 M%d %d v6' % (x + 6, y + 8, x + 11, y + 5), 1.0, .8))
    else:                                                                                                     # información: tambores de datos y un legajo
        for x in (-91, -63):
            b.append(P('M%d -38 V-62 a12 4.2 0 0 1 24 0 V-38' % x, 1.5, fill=SOL)); b.append(P('M%d -62 a12 4.2 0 0 0 24 0 M%d -54 a12 4.2 0 0 0 24 0 M%d -46 a12 4.2 0 0 0 24 0' % (x, x, x), 1.1, .9))
        for i in range(5):
            b.append(P('M%d %d h24' % (-34 + (i % 2) * 2, -40 - 3.4 * i), 1.3, .9))
        b.append(P('M-33 -57 l8 -7 h16 v7', 1.2, .9))
    b.append('<rect x="-102" y="-38" width="100" height="23" fill="%s" stroke="%s" class="ln" style="--w:1.4"/>' % (INK, INK))
    b.append('<text %s y="-22.3" text-anchor="middle" class="wg">%s</text>' % ('transform="scale(-1 1)" x="52"' if espejo else 'x="-52"', nombre))
    b.append(rueda(-24, 7) + rueda(-80, 7))
    if chispa:                                                                                                # el golpe del enganche
        b.append(P('M6 -20 l-3 -9 M10 -19 l3 -10 M14 -15 l9 -5 M2 -15 l-9 -5', 1.4, t=chispa, d=.1, x=chispa + .3))
    return ''.join(b)


def tren(pre, espejo=False, chispas=False):
    d = ('<g id="%s_A">%s</g><g id="%s_B">%s</g><g id="%s_L">%s</g>' % (pre, vagon('MÓDULOS', 'cajas', espejo, T['a1'] if chispas else None),
                                                                        pre, vagon('INFORMACIÓN', 'datos', espejo, T['b1'] if chispas else None), pre, loco(pre)))
    return '<g id="%s">%s</g>' % (pre, ('<g transform="scale(-1 1)">%s</g>' % d) if espejo else d)


def tunel_xy(q, lado, ya):
    """Punto del túnel (línea oculta) a q de la boca de entrada. lado = +1 derecha, -1 izquierda."""
    a = math.pi * 35
    if q < 20: dx, dy = q, 0.0
    elif q < 20 + a: th = (q - 20) / 70; dx, dy = 20 + 70 * math.sin(th), 70 - 70 * math.cos(th)
    elif q < 20 + a + VV: dx, dy = 90.0, 70 + (q - 20 - a)
    elif q < 20 + 2 * a + VV: th = (q - 20 - a - VV) / 70; dx, dy = 20 + 70 * math.cos(th), 70 + VV + 70 * math.sin(th)
    else: dx, dy = 20 - (q - 20 - 2 * a - VV), float(VV + 140)
    return ((XR if lado > 0 else XL) + lado * dx, ya + dy)


def monte(lado, ya, yb, pp, n):
    """Macizo con el túnel dentro: contorno a mano, rayado a 45° y la vía oculta en línea punteada."""
    cx = 1002 if lado > 0 else 78
    X = lambda dd: cx + lado * dd
    j = lambda: rnd.uniform(-4, 4)
    pts = [(X(0), ya + 8), (X(0), ya - 80), (X(10) + j(), ya - 102), (X(44), ya - 120 + j()), (X(92), ya - 134 + j()), (X(146), ya - 124 + j()), (X(206), ya - 150 + j()), (X(300), ya - 128),
           (X(300), yb + 62), (X(196), yb + 46 + j()), (X(112), yb + 54 + j()), (X(44), yb + 40 + j()), (X(0), yb + 8), (X(0), yb - 80),
           (X(-5), yb - 122 + j()), (X(7), (ya + yb) / 2 + 12), (X(-4), ya + 62 + j())]
    dd = 'M' + ' L'.join('%.1f %.1f' % q for q in pts) + ' Z'
    xs = [q[0] for q in pts]; x0, x1 = min(xs), max(xs)
    hat = ''.join(L(x, ya - 170, x - (yb - ya + 260), yb + 90, 1.0, .24) for x in range(int(x0), int(x1 + yb - ya + 300), 22))
    s = '<clipPath id="mz%d"><path d="%s"/></clipPath><g clip-path="url(#mz%d)"><g class="ap" data-p="%.1f" data-o=".25" opacity="1">%s</g></g>' % (n, dd, n, pp, hat)
    s += P(dd, 2.2, p=pp, o=0, d=.7)
    q = 4.0
    while q < LT - 6:                                                                                         # la vía dentro del macizo: línea oculta
        (xa, ya_), (xb, yb_) = tunel_xy(q, lado, ya), tunel_xy(q + 10, lado, ya)
        s += '<path d="M%.1f %.1f L%.1f %.1f" stroke="%s" class="ln ap" style="--w:1.8" opacity=".8" data-p="%.1f" data-o="0" fill="none"/>' % (xa, ya_, xb, yb_, INK, (P1 if lado > 0 else P3) + q)
        s += '<path d="M%.1f %.1f L%.1f %.1f" stroke="%s" class="ln dj" style="--w:2.4" data-pj="%.1f" fill="none"/>' % (xa, ya_, xb, yb_, JADEB, (P1 if lado > 0 else P3) + q)
        q += 19
    return s


def boca(lado, y, pp):
    """Portal del túnel visto de canto: un muro con hiladas."""
    x = 995 if lado > 0 else 71
    s = P('M%d %d V%d H%d V%d Z' % (x, y + 8, y - 82, x + 14, y + 8), 2.0, fill=SOL, p=pp, o=.1, d=.3) + P('M%d %d H%d' % (x - 5, y - 82, x + 19), 2.8, p=pp, o=.3, d=.1)
    s += ''.join(P('M%d %d h14' % (x, y - 12 - 14 * i), .9, .6, p=pp, o=.34 + .02 * i, d=.06) for i in range(5))
    return s


def estacion(i, f, x):
    y = YS[f]; pp = p_de(f, x) - (64 if f == 1 else 92)
    s = P(('M%d %d v-8 h-156 v8' % (x + 64, y)) if f == 1 else ('M%d %d v-8 h156 v8' % (x - 92, y)), 2.0, p=pp, o=0, d=.26)
    s += ''.join(P('M%d %d v8' % (x - 92 + 17.3 * k, y - 8), .9, .5, p=pp, o=.1 + .01 * k, d=.05) for k in range(1, 9))
    s += '<path id="hj%d" d="M%d %d V%d H%d L%d %d L%d %d H%d V%d Z" fill="%s" opacity="0"/>' % (i, x - 84, y - 8, y - 44, x - 93, x - 58, y - 63, x - 23, y - 44, x - 32, y - 8, JADES)
    s += P('M%d %d V%d H%d V%d' % (x - 84, y - 8, y - 44, x - 32, y - 8), 2.0, p=pp, o=.08, d=.26)                       # caseta
    s += P('M%d %d L%d %d L%d %d Z' % (x - 93, y - 44, x - 58, y - 63, x - 23, y - 44), 2.0, p=pp, o=.16, d=.26)
    s += P('M%d %d v-21 h13 v21 M%d %d h9 v11 h-9 Z M%d %d h9 v11 h-9 Z' % (x - 64.5, y - 8, x - 79, y - 37, x - 46, y - 37), 1.2, .9, p=pp, o=.24, d=.24)
    s += L(x, y - 8, x, y - 81, 1.8, p=pp, o=.22, d=.14) + P('M%d %d h10' % (x - 5, y - 8), 2.6, p=pp, o=.2, d=.05)          # poste de la bandera
    disco = ('<circle cx="%d" cy="%d" r="19" fill="%s" class="ap" data-p="%.1f" data-o=".3"/>' % (x, y - 100, SOL, pp) + P(circ(x, y - 100, 19), 2.2, p=pp, o=.3, d=.26)
             + '<g class="ap" data-p="%.1f" data-o=".42">%s</g>' % (pp, texto(x, y - 93, '%02d' % (i + 1), 'nu', anchor='middle')))
    enc = '<g id="fe%d" opacity="0"><circle cx="%d" cy="%d" r="20" fill="%s" stroke="%s" class="ln" style="--w:1.8"/>%s</g>' % (
        i, x, y - 100, ORO if i == 7 else JADE, ORO if i == 7 else JADEB, texto(x, y - 93, '%02d' % (i + 1), 'nuO' if i == 7 else 'nuL', anchor='middle'))
    s += '<g id="fl%d">%s%s</g>' % (i, disco, enc)
    for k, ln in enumerate(FASES[i]):
        kw = dict(t=.3 + .22 * k) if i == 0 else dict(p=pp, o=.36 + .14 * k)
        s += texto(x, y + 37 + 25 * k, ln, 'sn', ancho=len(ln) * 12.6 + 10, anchor='middle', alto=34, **kw)
    return s


def senal(k, f, x):
    y = YS[f]; pp = p_de(f, x) - 8
    s = P('M%d %d h12' % (x - 6, y - 1), 2.4, p=pp, o=0, d=.06) + L(x, y - 1, x, y - 77, 2.0, p=pp, o=.03, d=.2)
    s += P('M%d %d h6 M%d %d h6 M%d %d h6' % (x - 3, y - 20, x - 3, y - 36, x - 3, y - 52), 1.0, .7, p=pp, o=.18, d=.1)
    s += P(circ(x, y - 88, 11), 2.0, fill=SOL, p=pp, o=.2, d=.22)
    s += '<g id="sb%d">%s</g>' % (k, P('M%d %d h13' % (x - 6.5, y - 88), 3.4, p=pp, o=.38, d=.08))
    s += '<g id="so%d" opacity="0"><circle cx="%d" cy="%d" r="12" fill="%s"/><path d="M%.1f %.1f l4 4.4 l7 -8.6" stroke="%s" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>' % (k, x, y - 88, JADEB, x - 5.5, y - 88.2, NEGRO)
    return s


def logo_pdl(x, y, ancho):
    """Logotipo de PUNTA DE LANZA entero en blanco (el original trae la punta en dorado)."""
    s = open(ASS + 'pdl_linea_claro.svg', encoding='utf-8').read()
    cuerpo = re.sub(r'fill="#[0-9A-Fa-f]{3,6}"', 'fill="#FFFFFF"', s[s.index('>', s.index('<svg')) + 1:s.rindex('</svg>')])
    return '<g transform="translate(%.1f %.1f) scale(%.4f)" style="filter:brightness(0) invert(1)">%s</g>' % (x, y, ancho / 750.7, cuerpo)


def mundo_svg():
    o = []
    # ---------- macizos y túneles ----------
    o.append('<g id="montes" class="bajo">%s%s</g>' % (monte(1, Y1, Y2, 930, 1), monte(-1, Y2, Y3, p_de(1, 150), 2)))
    # ---------- vía: riel, base y durmientes ----------
    va, v = [], []
    for n, (y, xa, xb) in enumerate(((Y1, -200, XR), (Y2, XR, XL), (Y3, XL, 1044))):
        if n == 1: va, v = v, []
        v.append('<path id="r%d" d="M%d %d H%d" stroke="%s" class="ln" style="--w:2.8" fill="none"/>' % (n, xa, y, xb, INK))
        v.append('<path id="rb%d" d="M%d %d H%d" stroke="%s" class="ln" style="--w:1" opacity=".5" fill="none"/>' % (n, xa, y + 10, xb, INK))
        for x in range(min(xa, xb) + 8, max(xa, xb) - 4, 16):
            v.append('<path d="M%d %d v6" stroke="%s" class="ln ap" style="--w:2.4" opacity=".75" data-p="%.1f" data-o="0" fill="none"/>' % (x, y + 2.5, INK, p_de(n, x)))
    v.append('<path id="sigue" d="M1052 %d H1101" stroke="%s" class="ln ap" style="--w:2.8" stroke-dasharray="11 8" data-p="%.1f" data-o="0" fill="none"/>' % (Y3, INK, p_de(2, 1060)))   # la vía sigue (soporte continuo)
    v.append(P('M1106 %d l13 7 l-13 7' % (Y3 - 7), 2.4, p=p_de(2, 1104), o=0, d=.12))
    o.append('<g id="viab">%s</g>' % ''.join('<path id="rk%d" d="M%d %.1f H%d" stroke="%s" stroke-width="12" fill="none" visibility="hidden"/>' % (n, xa, y + 5.5, xb, JADES) for n, (y, xa, xb) in enumerate(((Y1, 158, XR), (Y2, XR, XL), (Y3, XL, 1044)))))
    o.append('<g id="via">%s</g><g id="via2" class="bajo">%s</g>' % (''.join(va), ''.join(v)))
    # ---------- estaciones y señales ----------
    o.append('<g id="viaj">%s</g>' % ''.join('<path id="rj%d" d="M%d %d H%d" stroke="%s" class="ln" style="--w:3.4" fill="none" visibility="hidden"/>' % (n, xa, y, xb, JADEB) for n, (y, xa, xb) in enumerate(((Y1, 158, XR), (Y2, XR, XL), (Y3, XL, 1044)))))
    o.append('<g id="estaciones">%s</g><g class="bajo">%s</g>' % (''.join(estacion(i, f, x) for i, (f, x) in enumerate(EST) if f == 0), ''.join(estacion(i, f, x) for i, (f, x) in enumerate(EST) if f > 0)))
    o.append('<g id="senales">%s</g><g class="bajo">%s</g>' % (''.join(senal(k, f, x) for k, (f, x) in enumerate(SEN) if f == 0), ''.join(senal(k, f, x) for k, (f, x) in enumerate(SEN) if f > 0)))
    # ---------- llamada «Tu proyecto» (primer tiempo) ----------
    o.append('<g id="llamada">%s%s%s%s</g>' % ('<circle cx="322" cy="%d" r="3" fill="%s" class="ap" data-t="0.55"/>' % (Y1 - 44, INK),
                                              L(322, Y1 - 44, 377, Y1 - 126, 1.5, t=.6, d=.2, x=T['b2'] - .1), L(377, Y1 - 126, 498, Y1 - 126, 1.5, t=.8, d=.2, x=T['b2'] - .14),
                                              texto(380, Y1 - 135, 'Tu proyecto', 'rot', t=.95, ancho=122, alto=30)))
    # ---------- cota «Carga» (se estira con cada vagón) ----------
    o.append('<g id="cota" opacity="0"><path id="cotal" stroke="%s" class="ln" style="--w:1.4" fill="none"/>%s</g>' % (INK, '<text id="cotat" y="%d" class="cot" text-anchor="middle">Carga</text>' % (Y1 + 114)))
    # ---------- trenes: uno por tramo, recortado en las bocas del túnel ----------
    o.append('<clipPath id="cl0"><rect x="-3000" y="%d" width="4002" height="260"/></clipPath><clipPath id="cl1"><rect x="78" y="%d" width="924" height="260"/></clipPath>'
             '<clipPath id="cl2"><rect x="78" y="%d" width="4000" height="260"/></clipPath>' % (Y1 - 200, Y2 - 200, Y3 - 200))
    o.append('<g clip-path="url(#cl0)">%s</g><g clip-path="url(#cl1)">%s</g><g clip-path="url(#cl2)">%s</g>' % (tren('tn1', chispas=True), tren('tn2', espejo=True), tren('tn3')))
    o.append('<g id="bocas" class="bajo">%s%s%s%s</g>' % (boca(1, Y1, 940), boca(1, Y2, P2 - 30), boca(-1, Y2, p_de(1, 140)), boca(-1, Y3, P4 - 30)))
    o.append('<g id="ocultos">%s</g>' % ''.join('<circle class="oc" r="%g" fill="%s" opacity="0"/>' % (r, INK) for r in (5.5, 4, 4)))
    o.append('<g id="humo">%s</g>' % ''.join('<circle class="pu ln" r="4" fill="none" stroke="%s" style="--w:1.4" opacity="0"/>' % INK for _ in range(9)))
    # ---------- detalle ampliado de la señal ----------
    sx, sy = LUPA_S; t0 = T['lup']
    d = ['<circle cx="440" cy="%d" r="18" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.5" fill="none" stroke-dasharray="6 5"/>' % (Y1 - 88, INK, t0),
         L(438, Y1 - 106, 431, Y1 - 167, 1.4, t=t0 + .08, d=.14)]
    d.append('<circle cx="%d" cy="%d" r="%d" fill="%s" class="ap" data-t="%.2f"/>' % (sx, sy, LR, SOL, t0 + .15))
    d.append(P(circ(sx, sy, LR), 3.0, t=t0 + .15, d=.5))
    det = P('M%d %d V%d M%d %d V%d' % (sx - 5, sy + 12, sy + 74, sx + 5, sy + 12, sy + 74), 2.0, t=t0 + .4, d=.2)                 # poste
    det += P(circ(sx, sy - 22, 31), 3.4, fill=SOL, t=t0 + .45, d=.4)
    det += '<g id="lbar">%s</g>' % P('M%d %d h38' % (sx - 19, sy - 22), 8.0, t=t0 + .8, d=.14)                                    # en alto
    det += '<g id="lopen" opacity="0"><circle cx="%d" cy="%d" r="32.5" fill="%s"/><path id="lpal" d="M%d %d l11 12 l20 -25" stroke="%s" stroke-width="7.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>' % (sx, sy - 22, JADE, sx - 15, sy - 23, MARFIL)
    det += '<g id="pla">%s%s%s</g>' % (P('M%d %d h92 v40 h-92 Z' % (sx - 46, sy + 17), 1.8, fill=SOL, t=t0 + .6, d=.35),
                                      texto(sx, sy + 33.5, 'Decisión', 'pl', t=t0 + .85, ancho=70, anchor='middle', alto=22), texto(sx, sy + 50.5, 'pendiente', 'pl', t=t0 + 1.0, ancho=76, anchor='middle', alto=22))
    det += '<g id="plb" opacity="0"><rect x="%d" y="%d" width="94" height="42" fill="%s"/>%s%s</g>' % (sx - 47, sy + 16, JADE, texto(sx, sy + 33.5, 'Decisión', 'plB', anchor='middle'), texto(sx, sy + 50.5, 'a tiempo', 'plB', anchor='middle'))
    d.append('<clipPath id="lupa"><circle cx="%d" cy="%d" r="%d"/></clipPath><g clip-path="url(#lupa)">%s</g>' % (sx, sy, LR - 1, det))
    d.append(P(circ(sx, sy, LR), 3.6, c=JADEB, t=T['open'] + .04, d=.4))                                                             # el aro del detalle pasa a jade
    # ---------- el reloj ----------
    rx, ry = LUPA_R; t1 = T['rel']
    d.append('<circle cx="%d" cy="%d" r="%d" fill="%s" class="ap" data-t="%.2f"/>' % (rx, ry, LR, SOL, t1))
    d.append(P(circ(rx, ry, LR), 3.0, t=t1, d=.5) + P(circ(rx, ry, LR - 7), 1.0, .6, t=t1 + .12, d=.45))
    d.append('<clipPath id="csec"><path id="sector" d="M0 0"/></clipPath><g clip-path="url(#csec)">%s</g>' % ''.join(L(x, ry - LR, x - 2 * LR, ry + LR, 1.1, .55) for x in range(rx - LR, rx + 3 * LR, 9)))
    for k in range(12):
        a = math.pi * k / 6; r0 = LR - (22 if k % 3 == 0 else 15)
        d.append(P('M%.1f %.1f L%.1f %.1f' % (rx + r0 * math.sin(a), ry - r0 * math.cos(a), rx + (LR - 9) * math.sin(a), ry - (LR - 9) * math.cos(a)), 3.0 if k % 3 == 0 else 1.5, t=t1 + .3 + .025 * k, d=.08))
    d.append('<g class="ap" data-t="%.2f"><path id="manH" d="M%d %d V%d" stroke="%s" class="ln" style="--w:4.6" fill="none"/><path id="manM" d="M%d %d V%d" stroke="%s" class="ln" style="--w:2.6" fill="none"/>'
             '<circle cx="%d" cy="%d" r="4.5" fill="%s"/></g>' % (t1 + .5, rx, ry + 6, ry - 34, INK, rx, ry + 9, ry - 54, INK, rx, ry, INK))
    o.append('<g id="lupas">%s</g>' % ''.join(d))
    # ---------- llegada a «Go Live» ----------
    gx, gy = 550, Y3
    ray = ''.join(P('M%.1f %.1f L%.1f %.1f' % (gx + 26 * math.cos(a), gy - 100 + 26 * math.sin(a), gx + 37 * math.cos(a), gy - 100 + 37 * math.sin(a)), 2.4, c=ORO, t=T['go'] + .06 + .015 * k, d=.1)
                  for k, a in enumerate(math.radians(q) for q in (-150, -120, -90, -60, -30, 180, 0)))
    o.append('<g id="golive"><g id="rayos">%s</g><g id="glp" opacity="0"><rect x="%d" y="%d" width="168" height="52" fill="%s"/>%s</g></g>' % (ray, gx - 84, gy + 14, ORO, texto(gx, gy + 53, 'Go Live', 'gl', anchor='middle')))
    # ---------- cartela ----------
    kx, ky, kw, a1, a2, tc = 40, 1466, 1000, 106, 84, T['car']
    k = [P('M%d %d h%d v%d h%d Z' % (kx, ky, kw, a1 + a2, -kw), 2.4, t=tc, d=.7), P('M%d %d h%d' % (kx, ky, kw), 6.0, c=ORO, t=tc + .2, d=.6), L(kx, ky + a1, kx + kw, ky + a1, 1.8, t=tc + .3, d=.35), L(kx + 520, ky + a1, kx + 520, ky + a1 + a2, 1.4, .9, t=tc + .5, d=.15)]
    k.append('<clipPath id="clogo"><rect class="esc" data-t="%.2f" data-w="640" data-d=".5" x="%d" y="%d" width="0" height="%d"/></clipPath><g clip-path="url(#clogo)">%s</g>' % (tc + .45, kx, ky, a1, logo_pdl(kx + 18, ky + 4, 536)))
    k.append(texto(kx + 30, ky + a1 + 55, 'Preguntas frecuentes', 'val', t=tc + .8, ancho=440, alto=50))
    k.append(texto(kx + 548, ky + a1 + 55, 'www.stones.mx/blog', 'val', t=tc + 1.0, ancho=420, alto=50))
    o.append('<g id="cartela">%s</g>' % ''.join(k))
    datos = dict(Y=YS, P1=P1, P2=P2, P3=P3, P4=P4, PA=PA, PB=PB, PGO=PGO, T=T, HK=HK, DUR=DUR, LR=LR, RX=rx, RY=ry,
                 est=[dict(i=i, f=f, x=x, p=p_de(f, x)) for i, (f, x) in enumerate(EST)], sen=[dict(k=k, f=f, x=x, p=p_de(f, x)) for k, (f, x) in enumerate(SEN)])
    return ''.join(o), datos


JS = r'''
const D=__DATOS__, T=D.T, Y1=D.Y[0], Y2=D.Y[1], Y3=D.Y[2], P1=D.P1, P2=D.P2, P3=D.P3, P4=D.P4, PGO=D.PGO;
const $=id=>document.getElementById(id), cam=$('cam'), tl=M.tl;
const cl=(v,a,b)=>Math.max(a,Math.min(b,v)), c01=v=>cl(v,0,1), lerp=(a,b,k)=>a+(b-a)*k;
const ss=u=>{u=c01(u);return u*u*(3-2*u);}, sn=u=>.5-.5*Math.cos(Math.PI*c01(u)), E=n=>gsap.parseEase(n), e3=u=>1-Math.pow(1-c01(u),3);
// ---------- la ruta ----------
const LT=P2-P1, QA=Math.PI*35, VV=Y2-Y1-140;
function tun(q){ if(q<20) return [q,0]; if(q<20+QA){const th=(q-20)/70; return [20+70*Math.sin(th),70-70*Math.cos(th)];} if(q<20+QA+VV) return [90,70+(q-20-QA)];
  if(q<20+2*QA+VV){const th=(q-20-QA-VV)/70; return [20+70*Math.cos(th),70+VV+70*Math.sin(th)];} return [20-(q-20-2*QA-VV),VV+140]; }
function ruta(p){ if(p<=P1) return {x:p,y:Y1,f:0}; if(p<P2){const d=tun(p-P1); return {x:1000+d[0],y:Y1+d[1],f:-1};} if(p<=P3) return {x:1000-(p-P2),y:Y2,f:1};
  if(p<P4){const d=tun(p-P3); return {x:80-d[0],y:Y2+d[1],f:-2};} return {x:80+(p-P4),y:Y3,f:2}; }
// ---------- la cabeza del trazo ----------
function hlin(t){ const K=D.HK; if(t<=K[0][0]) return K[0][1]; for(let i=1;i<K.length;i++) if(t<=K[i][0]){const a=K[i-1],b=K[i]; return a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0]);} return K[K.length-1][1]; }
function head(t){ let s=0; for(let j=-2;j<=2;j++) s+=hlin(t+j*.055); return s/5; }
function inv(f,p,a,b){ if(f(a)>=p) return -1; for(let i=0;i<44;i++){const m=(a+b)/2; if(f(m)<p) a=m; else b=m;} return b; }
const tHead=p=>inv(head,p,0,T.fin_trazo+.4);
const when=el=>el.dataset.t!==undefined?parseFloat(el.dataset.t):(q=>q<0?-1:q+parseFloat(el.dataset.o||0))(tHead(parseFloat(el.dataset.p)));
// ---------- el tren ----------
function pT(t){ if(t<=T.av0) return D.PA; if(t<T.av1) return lerp(D.PA,D.PB,sn((t-T.av0)/(T.av1-T.av0))); if(t<=T.sal) return D.PB; if(t>=T.go) return PGO;
  const TT=T.go-T.sal, ta=.9, td=1.1, Dd=PGO-D.PB, vm=Dd/(TT-ta/2-td/2), u=t-T.sal;
  if(u<ta) return D.PB+vm*u*u/(2*ta); if(u<TT-td) return D.PB+vm*(u-ta/2); return PGO-vm*(TT-u)*(TT-u)/(2*td); }
const tTren=p=>inv(pT,p,T.sal,T.go);
const muelle=v=>v<0?0:Math.exp(-9*v)*Math.sin(22*v);
const tiron=t=>3.4*muelle(t-T.a1)+3.4*muelle(t-T.b1);
function off(t,t0,t1){ if(t<t0) return 9999; if(t<t1){const u=(t-t0)/(t1-t0); return 330*(1-u)*(1-.45*u);} const v=t-t1; return 5*Math.exp(-8*v)*Math.abs(Math.sin(15*v)); }
const INST=['tn1','tn2','tn3'].map(id=>{ const part=s=>{const e=$(id+'_'+s); return {e, rd:[...e.querySelectorAll('.rd')].map(r=>({r,cx:+r.dataset.cx,R:+r.dataset.r}))};};
  return {g:$(id), L:part('L'), A:part('A'), B:part('B'), bi:$(id+'_bi')}; });
const gira=(part,dist)=>part.rd.forEach(w=>w.r.setAttribute('transform','rotate('+(dist/w.R*57.2958).toFixed(2)+' '+w.cx+' '+(-w.R)+')'));
function chim(t){ const p=pT(t); let x=p-21; if(x<994) return {x:x,y:Y1-68,v:1}; x=1000-(p-P2)+21; if(x>88&&x<994) return {x:x,y:Y2-68,v:-1}; x=80+(p-P4)-21; if(x>88) return {x:x,y:Y3-68,v:1}; return null; }
const PU=[...document.querySelectorAll('.pu')], OC=[...document.querySelectorAll('.oc')], NP=PU.length, TAU=.2, VIDA=1.2;
const azar=n=>{const s=Math.sin(n*127.1+3.7)*43758.5453; return s-Math.floor(s);};
// ---------- cámara: tomas y viajes entre tomas ----------
const TOMA={
  s1:t=>{const s=2.8-.25*sn(t/3.75); return {x:335+27*sn(t/3.75), y:Y1-320/s, s:s};},
  s2:t=>{const h=ruta(head(t)); return {x:430+230*ss((h.x-150)/780), y:h.y+76, s:1.45};},
  s3:t=>({x:540, y:1212-5*sn((t-7.2)/1.2), s:.8+.012*sn((t-7.2)/1.2)}),
  s4:t=>({x:272-92*sn((t-8.9)/2.7), y:Y1-79, s:2.4}),
  s5:t=>{const s=2.3+.04*sn((t-12.9)/3.4); return {x:253, y:Y1-280/s, s:s};},
  s7:t=>({x:540, y:991-3*sn((t-18)/7.5), s:.77+.022*sn((t-18)/7.5)+.008*sn((t-T.go)/5.1)})};
const VIAJE=[['s1','s2',T.b2,T.s2,'power2.inOut'],['s2','s3',T.w0,T.w1,'power2.inOut'],['s3','s4',T.b3,T.s4,'power3.inOut'],['s4','s5',T.av0-.1,T.av1,'sine.inOut'],['s5','s7',T.c0,T.c1,'power2.inOut']];
function camara(t){ let cur='s1';
  for(const v of VIAJE){ if(t<v[2]) break;
    if(t<v[3]){ const A=TOMA[v[0]](t), B=TOMA[v[1]](t), k=E(v[4])((t-v[2])/(v[3]-v[2])), s=Math.exp(lerp(Math.log(A.s),Math.log(B.s),k));
      const kp=Math.abs(A.s-B.s)<1e-3?k:(1/s-1/A.s)/(1/B.s-1/A.s); return {x:lerp(A.x,B.x,kp), y:lerp(A.y,B.y,kp), s:s}; }
    cur=v[1]; }
  return TOMA[cur](t); }
window.vel=t=>{ const a=camara(t), b=camara(t+1/30), dx=Math.abs(b.x-a.x)*a.s, dy=Math.abs(b.y-a.y)*a.s, dz=Math.abs(Math.log(b.s/a.s))*700; return [Math.hypot(dx,dy)+dz, Math.abs(pT(t+1/30)-pT(t))*a.s*.9, dx, dy, dz]; };
// ---------- trazos que se dibujan solos ----------
document.querySelectorAll('.tr').forEach(el=>{
  const Lg=el.getTotalLength(), t=when(el), d=parseFloat(el.dataset.d||Math.min(.5,Math.max(.12,Lg/900)));
  el.style.strokeDasharray=Lg+' '+(Lg+4);
  if(t<=0) el.style.strokeDashoffset=0;
  else { el.style.strokeDashoffset=Lg; el.style.visibility='hidden'; tl.set(el,{visibility:'visible'},t); tl.to(el,{strokeDashoffset:0,duration:d,ease:'power1.inOut'},t); }
  if(el.dataset.x){ const x=parseFloat(el.dataset.x); tl.to(el,{strokeDashoffset:Lg,duration:.22,ease:'power2.in'},x); tl.set(el,{visibility:'hidden'},x+.23); }
});
document.querySelectorAll('.ap').forEach(el=>{ const t=when(el), op=parseFloat(el.getAttribute('opacity')||1); if(t<=0) return; gsap.set(el,{opacity:0}); tl.to(el,{opacity:op,duration:.16,ease:'power2.out'},t); });
document.querySelectorAll('.esc').forEach(el=>{ const t=when(el), w=parseFloat(el.dataset.w); if(t<=0){el.setAttribute('width',w); return;} tl.to(el,{attr:{width:w},duration:parseFloat(el.dataset.d||.3),ease:'power1.inOut'},t); });
// la llamada del primer tiempo se retira
tl.to('#llamada',{opacity:0,duration:.14,ease:'power2.in'},T.b2-.14);
// ola de las nueve banderas al abrirse la lámina
D.est.forEach(e=>{ tl.fromTo('#fl'+e.i,{scale:1},{scale:1.32,svgOrigin:e.x+' '+(D.Y[e.f]-100),duration:.11,ease:'power2.out',yoyo:true,repeat:1,immediateRender:false},T.ola+.055*e.i); });
// lo de abajo se atenúa mientras la cámara está con el tren
tl.to('.bajo',{opacity:.1,duration:.35,ease:'power1.inOut'},T.s4-.3); tl.to('.bajo',{opacity:1,duration:.5,ease:'power1.inOut'},T.c0);
// cota
tl.to('#cota',{opacity:1,duration:.12},T.a1+.02); tl.to('#cota',{opacity:0,duration:.2,ease:'power2.in'},T.cotax);
// detalle de la señal y reloj: se abren y se retiran
tl.set('#lbar',{opacity:0},T.open); tl.fromTo('#lopen',{opacity:0,scale:.5,svgOrigin:'__SX__ __SYD__'},{opacity:1,scale:1,duration:.26,ease:'back.out(2.2)',immediateRender:false},T.open);
tl.fromTo('#lpal',{strokeDasharray:'60 60',strokeDashoffset:60},{strokeDashoffset:0,duration:.2,ease:'power2.out',immediateRender:false},T.open+.1);
tl.set('#pla',{opacity:0},T.open+.12); tl.fromTo('#plb',{opacity:0},{opacity:1,duration:.12,immediateRender:false},T.open+.12);
tl.to('#lupas',{opacity:0,duration:.3,ease:'power2.in'},T.lupx);
// el tramo oculto ya recorrido, en jade
document.querySelectorAll('.dj').forEach(el=>{ gsap.set(el,{opacity:0}); tl.set(el,{opacity:1},tTren(parseFloat(el.dataset.pj)+20)); });
// todas las señales se abren, en ola, por delante del tren
D.sen.forEach((s,i)=>{ const t=T.open+.07*i, o=s.x+' '+(D.Y[s.f]-88); tl.set('#sb'+s.k,{opacity:0},t); tl.fromTo('#so'+s.k,{opacity:0,scale:.4,svgOrigin:o},{opacity:1,scale:1,duration:.24,ease:'back.out(2.6)',immediateRender:false},t); });
// la locomotora pasa a jade con la decisión a tiempo
tl.to('[data-lj]',{fill:'#0E6A4E',duration:.3,ease:'power1.inOut'},T.open+.15);
// las banderas se encienden al paso del tren (y la caseta queda en jade)
D.est.forEach(e=>{ if(e.i>7) return; const t=e.i==0?T.sal:tTren(e.p+6), o=e.x+' '+(D.Y[e.f]-100); tl.to('#hj'+e.i,{opacity:1,duration:.25,ease:'power1.out'},t+.05); tl.fromTo('#fe'+e.i,{opacity:0,scale:.5,svgOrigin:o},{opacity:1,scale:1,duration:.22,ease:'back.out(2.6)',immediateRender:false},t); });
tl.fromTo('#glp',{opacity:0,scale:.7,svgOrigin:'550 '+(Y3+40)},{opacity:1,scale:1,duration:.24,ease:'back.out(2.2)',immediateRender:false},T.go+.12);
// ---------- titulares (fijos a la pantalla) ----------
const f1=M.porPalabra('#t1',.10); M.quieto('#t1',f1+.05,T.b2-.05); M.corta('#t1',T.b2);
M.linea('#t2k',T.t2,{dur:.16}); M.tinta('#t2',T.t2+.1,{espera:.12,cada:.09}); M.quieto('#t2',T.t2+1,T.t2x-.3); M.sale('#t2',T.t2x,{dur:.16}); M.sale('#t2k',T.t2x,{dur:.16});
M.linea('#t3a',T.t3,{dur:.18}); M.linea('#t3b',T.t3+.2,{dur:.18}); M.linea('#t3c',T.a1+.04,{dur:.16}); M.linea('#t3d',T.b1+.04,{dur:.16}); M.quieto('#t3',T.b1+.3,T.t3x-.3); M.sale('#t3',T.t3x,{dur:.16});
M.tinta('#t4',T.t4,{espera:.12,cada:.1}); M.quieto('#t4',T.t4+1,T.t4x-.3); M.sale('#t4',T.t4x,{dur:.16});
M.porPalabra('#t5a',T.t5,{cada:.075}); M.linea('#t5c',T.t5c,{dur:.2}); M.quieto('#t5',T.t5c+.4,T.t5x-.3); M.sale('#t5',T.t5x,{dur:.16});
M.linea('#t6a',T.t6,{dur:.2}); M.linea('#t6b',T.t6+.22,{dur:.2}); M.linea('#t6c',T.t6c,{dur:.22}); M.quieto('#t6',T.t6c+.4,D.DUR);
M.listo(D.DUR);
// ---------- lo que se calcula en cada cuadro ----------
const R=[0,1,2].map(n=>({a:$('r'+n),b:$('rb'+n)})), LR_=[1200,920,964], RJ=[0,1,2].map(n=>$('rj'+n)), RK=[0,1,2].map(n=>$('rk'+n)), LJ=[842,920,964];
RJ.concat(RK).forEach((e,i)=>{e.style.strokeDasharray=LJ[i%3]+' '+(LJ[i%3]+10);});
R.forEach((r,n)=>{ [r.a,r.b].forEach(e=>{e.style.strokeDasharray=LR_[n]+' '+(LR_[n]+10);}); });
const rayos=$('rayos'), sigue=$('sigue'), cotal=$('cotal'), cotat=$('cotat'), manH=$('manH'), manM=$('manM'), sector=$('sector');
function aplica(t){
  const c=camara(t), sh=4*muelle(t-T.a1)+4*muelle(t-T.b1)+3*muelle(t-T.av1+.05)+3*muelle(t-T.go+.05);
  cam.setAttribute('transform','translate('+(540-c.x*c.s)+' '+(960-(c.y+sh/c.s)*c.s)+') scale('+c.s+')');
  cam.style.setProperty('--k',Math.pow(c.s,-.5));
  const h=head(t), rev=[cl(h+200,0,1200), cl(h-P2,0,920), cl(h-P4,0,964)];
  R.forEach((r,n)=>{ const o=LR_[n]-rev[n]; r.a.style.strokeDashoffset=o; r.b.style.strokeDashoffset=o; r.a.style.visibility=r.b.style.visibility=rev[n]>0?'visible':'hidden'; });
  // tren
  const p=pT(t)+tiron(t), oA=off(t,T.a0,T.a1), oB=off(t,T.b0,T.b1), tiem=t>T.av1&&t<T.sal?.5*Math.sin(t*38):0;
  INST[0].g.setAttribute('transform','translate('+p.toFixed(2)+' '+(Y1+ (t>T.av1&&t<T.sal?.0:0))+')');
  INST[1].g.setAttribute('transform','translate('+(1000-(p-P2)).toFixed(2)+' '+Y2+')');
  INST[2].g.setAttribute('transform','translate('+(80+(p-P4)).toFixed(2)+' '+Y3+')');
  const a=p/13, c1=Math.cos(a), s1=Math.sin(a);
  INST.forEach(I=>{
    I.A.e.setAttribute('transform','translate('+(-120-Math.min(oA,3000)).toFixed(2)+' 0)'); I.B.e.setAttribute('transform','translate('+(-232-Math.min(oB,3000)).toFixed(2)+' 0)');
    I.A.e.style.visibility=oA>600?'hidden':'visible'; I.B.e.style.visibility=oB>600?'hidden':'visible';
    gira(I.L,p); gira(I.A,p-Math.min(oA,3000)); gira(I.B,p-Math.min(oB,3000));
    const x1=-50+6.5*c1, y1=-13+6.5*s1, x2=-80+6.5*c1;
    I.bi.setAttribute('d','M'+x1.toFixed(2)+' '+y1.toFixed(2)+' L'+x2.toFixed(2)+' '+y1.toFixed(2)+' M'+x1.toFixed(2)+' '+y1.toFixed(2)+' L-24 -15');
  });
  // el tramo ya recorrido queda en jade: corre de la estación 01 al tren cuando se abre la señal y luego lo sigue
  const pj=t<T.open+.1?-1e9:(t<T.sal?lerp(158,D.PB-20,e3((t-T.open-.1)/(T.sal-T.open-.1))):p-20), rj=[cl(pj-158,0,842),cl(pj-P2,0,920),cl(pj-P4,0,964)];
  [RJ,RK].forEach(G=>G.forEach((e,n)=>{ e.style.strokeDashoffset=LJ[n]-rj[n]; e.setAttribute('visibility',rj[n]>0?'visible':'hidden'); }));
  // vagones dentro del túnel: puntos sobre la línea oculta
  [56,172,284].forEach((d,i)=>{ const q=ruta(p-d), e=OC[i]; if(q.f<0&&t>T.sal){ e.setAttribute('cx',q.x.toFixed(1)); e.setAttribute('cy',q.y.toFixed(1)); e.setAttribute('opacity',1);} else e.setAttribute('opacity',0); });
  // humo
  const n0=Math.floor(t/TAU);
  for(let j=0;j<NP;j++){ const n=n0-j, e=PU[((n%NP)+NP)%NP], tb=n*TAU, ed=t-tb, q=(n>=0&&ed<VIDA)?chim(tb):null;
    if(!q){ e.setAttribute('opacity',0); continue; }
    const k=ed/VIDA, jx=(azar(n)-.5)*7, gr=tb>=T.go?1.6:1;
    e.setAttribute('cx',(q.x+jx*(.4+1.6*k)+16*ed*ed).toFixed(1)); e.setAttribute('cy',(q.y-4-gr*(40*(1-Math.exp(-2.1*ed))+14*ed)).toFixed(1));
    e.setAttribute('r',(gr*(2.6+(8+3*azar(n+9))*(1-Math.exp(-2.4*ed)))).toFixed(2)); e.setAttribute('opacity',(.9*Math.pow(1-k,1.25)).toFixed(3)); }
  // llegada: los rayos laten y la vía que sigue (soporte continuo) avanza
  const tg=t-T.go-.5; rayos.setAttribute('opacity',tg<0?1:(.35+.65*(.5+.5*Math.cos(tg*5.6))).toFixed(3));
  sigue.style.strokeDashoffset=(t>T.go?-((t-T.go)*24%19):0).toFixed(2);
  // cota «Carga»
  const xl=t<T.a1?214:(t<T.b1?lerp(214,106,e3((t-T.a1)/.3)):lerp(106,-6,e3((t-T.b1)/.3))), yc=Y1+92;
  cotal.setAttribute('d','M'+xl.toFixed(1)+' '+yc+' H214 M'+xl.toFixed(1)+' '+(yc-7)+' v14 M214 '+(yc-7)+' v14 M'+(xl-5).toFixed(1)+' '+(yc+5)+' l10 -10 M209 '+(yc+5)+' l10 -10');
  cotat.setAttribute('x',((xl+214)/2).toFixed(1));
  // reloj
  const tc=cl(t,T.rel0,T.open), am=(tc-T.rel0)*330, ah=am/7.2, ar=ah*Math.PI/180, RR=D.LR-8;
  manM.setAttribute('transform','rotate('+am.toFixed(2)+' '+D.RX+' '+D.RY+')'); manH.setAttribute('transform','rotate('+ah.toFixed(2)+' '+D.RX+' '+D.RY+')');
  sector.setAttribute('d',ah<.5?'M0 0':'M'+D.RX+' '+D.RY+' L'+D.RX+' '+(D.RY-RR)+' A'+RR+' '+RR+' 0 '+(ah>180?1:0)+' 1 '+(D.RX+RR*Math.sin(ar)).toFixed(2)+' '+(D.RY-RR*Math.cos(ar)).toFixed(2)+' Z');
}
window.setT=t=>{ M.tl.time(Math.max(0,t),false); aplica(Math.max(0,t)); };
window.setT(0);
'''


def pagina():
    svg, datos = mundo_svg()
    fu = ''.join("@font-face{font-family:Poppins;font-weight:%d;src:url('file://%sPoppins-%s.ttf')}" % (w, ASS, n) for w, n in ((300, 'Light'), (400, 'Regular'), (500, 'Medium')))
    css = fu + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0C0C0C}
body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Poppins,sans-serif;font-weight:300;color:#F3F2EE;-webkit-font-smoothing:antialiased}
#papel{position:absolute;inset:0;background:radial-gradient(ellipse 90% 70% at 50% 44%,#222222 0%,#171717 58%,#0C0C0C 100%)}
svg{position:absolute;left:0;top:0}
.ln{stroke-width:calc(var(--w)*var(--k,1)*1.25px);stroke-linecap:round;stroke-linejoin:round}
svg text{font-family:Poppins;fill:#F3F2EE}
svg text.sn{font-size:20px;font-weight:400;letter-spacing:.01em}
svg text.nu{font-size:20px;font-weight:500}
svg text.nuL{font-size:20px;font-weight:500;fill:#F4F1E8}
svg text.nuO{font-size:20px;font-weight:500;fill:#0B0B0B}
svg text.wg{font-size:12px;font-weight:500;letter-spacing:.05em;fill:#0B0B0B}
svg text.rot{font-size:12.5px;letter-spacing:.2em;font-weight:400;text-transform:uppercase}
svg text.cot{font-size:15px;letter-spacing:.22em;font-weight:400;text-transform:uppercase}
svg text.pl{font-size:13.5px;font-weight:400}
svg text.plB{font-size:13.5px;font-weight:500;fill:#F4F1E8}
svg text.gl{font-size:36px;font-weight:500;fill:#0B0B0B;letter-spacing:-.01em}
svg text.val{font-size:37px;font-weight:400;letter-spacing:.01em}
.h{position:absolute;left:100px;top:330px;font-size:92px;line-height:1.09;letter-spacing:-.037em;visibility:hidden}
.h em{font-style:normal;font-weight:400;display:inline-block;line-height:1;padding:.06em .17em .08em;background:#F3F2EE;color:#0B0B0B}
.h span.b{display:block}
.h.t2{top:1228px;font-size:82px}
#t2k{position:absolute;left:104px;top:1172px;font-size:28px;letter-spacing:.22em;font-weight:400;text-transform:uppercase;visibility:hidden}
.h.t3{font-size:80px}.h.t4{font-size:86px}.h.t5{font-size:76px;line-height:1.07}.h.t6{font-size:76px;line-height:1.07}
.h .pl.fj{background:#12805E;color:#F4F1E8}
.h .pl{display:inline-block;margin-top:20px;background:#D5B84F;color:#0B0B0B;font-weight:500;font-size:57px;letter-spacing:-.03em;line-height:1;padding:17px 24px 15px}
#marco{position:absolute;inset:34px;border:1.5px solid rgba(243,242,238,.2)}
'''
    js = JS.replace('__DATOS__', json.dumps(datos)).replace('__SX__', str(LUPA_S[0])).replace('__SYD__', str(LUPA_S[1] - 22))
    rej = ('<pattern id="r40" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="%s" stroke-width="1" opacity=".055"/></pattern>'
           '<pattern id="r200" width="200" height="200" patternUnits="userSpaceOnUse"><path d="M200 0H0V200" fill="none" stroke="%s" stroke-width="1.4" opacity=".1"/></pattern>' % (INK, INK))
    h = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>' + css + '</style></head><body><div id="papel"></div>'
         '<svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs>' + rej + '</defs><g id="cam">'
         '<rect x="-1400" y="-800" width="4000" height="4000" fill="url(#r40)"/><rect x="-1400" y="-800" width="4000" height="4000" fill="url(#r200)"/>' + svg + '</g></svg>'
         '<div id="marco"></div>'
         '<div class="h" id="t1"><em>¿Cuánto tarda</em><br>implementar Odoo?</div>'
         '<div id="t2k">Metodología STEP BY STEP</div>'
         '<div class="h t2" id="t2">El recorrido<br><em>es el mismo:</em><br>nueve estaciones.</div>'
         '<div class="h t3" id="t3" style="visibility:visible"><span class="b" id="t3a">Cambia cuánta</span><span class="b" id="t3b"><em>carga</em> llevas:</span><span class="b" id="t3c">módulos</span><span class="b" id="t3d">e información.</span></div>'
         '<div class="h t4" id="t4">Y cuánto <em>esperas</em><br>en cada señal.</div>'
         '<div class="h t5" id="t5" style="visibility:visible"><span class="b" id="t5a">Con decisiones<br>a tiempo, el tren</span><span class="pl fj" id="t5c">no se detiene.</span></div>'
         '<div class="h t6" id="t6" style="visibility:visible"><span class="b" id="t6a">La fecha no la pone</span><span class="b" id="t6b">el software.</span><span class="pl" id="t6c">La ponen las decisiones.</span></div>'
         '<script>' + open(GSAP).read() + '</script><script>' + open(LETRA).read() + '</script><script>' + js + '</script></body></html>')
    r = os.path.join(AQUI, 'plano.html'); open(r, 'w', encoding='utf-8').write(h)
    return r


def muestras(v):
    """Muestras por cuadro según la velocidad en pantalla (px por cuadro): desenfoque de movimiento solo en los barridos."""
    return 1 if v < 20 else 8 if v < 36 else 12 if v < 64 else 16 if v < 130 else 24


def titular(t):
    """Franja de pantalla (y0, y1) que ocupa el titular en el segundo t, o None."""
    for a, b, y0, y1 in ((0.0, T['b2'], 300, 560), (T['t2'], T['t2x'], 1160, 1515), (T['t3'], T['t3x'], 300, 700), (T['t4'], T['t4x'], 300, 545),
                         (T['t5'], T['t5x'], 300, 620), (T['t6'], DUR, 300, 620)):
        if a - .05 <= t <= b + .05: return (y0, y1)
    return None


def abre(pw, html):
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    errores = []
    pg.on('pageerror', lambda e: errores.append(str(e))); pg.on('console', lambda m: errores.append(m.text) if m.type == 'error' else None)
    pg.goto('file://' + html); pg.wait_for_timeout(600); pg.evaluate('document.fonts.ready')
    pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
    if errores: print('ERRORES JS:', errores[:5], flush=True)
    return b, pg


def cuadro(pg, ac, n):
    """Un cuadro terminado: con desenfoque de movimiento en los barridos y grano."""
    def foto(t):
        pg.evaluate('setT(%f)' % t)
        return cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg', quality=93), np.uint8), cv2.IMREAD_COLOR)
    t = n / FPS; vc, vt, dx, dy, dz = pg.evaluate('vel(%f)' % t); k = muestras(max(vc, vt))
    if k == 1:
        im = foto(t)
    else:
        acc = np.zeros((H, W, 3), np.float32)
        for j in range(k):
            cv2.accumulate(foto(t + (j + .5) / k * 0.6 / FPS), acc)
        im = cv2.convertScaleAbs(acc, alpha=1.0 / k)
        if vc >= 20:                                                                                 # barrido de cámara: funde las muestras, sin tocar el titular (fijo a la pantalla)
            g = 0.55 * 0.6 / k                                                                       # media separación entre muestras, por cada px de avance
            bl = cv2.GaussianBlur(im, (0, 0), sigmaX=min(6.0, max(0.8, g * (dx + .6 * dz))), sigmaY=min(6.0, max(0.8, g * (dy + .6 * dz)))); z = titular(t)
            if z: bl[z[0]:z[1], 60:1020] = im[z[0]:z[1], 60:1020]
            im = bl
    return ac.grano(im, n)


def snap(html, ts, carpeta):
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=2.0); os.makedirs(carpeta, exist_ok=True); rutas = []
    with sync_playwright() as pw:
        b, pg = abre(pw, html)
        for t in sorted(ts):
            r = os.path.join(carpeta, 'c_%s.jpg' % ('%06.3f' % t).replace('.', '_')); cv2.imwrite(r, cuadro(pg, ac, int(round(t * FPS))), [cv2.IMWRITE_JPEG_QUALITY, 90]); rutas.append(r)
        b.close()
    return rutas


def filma(html, salida):
    """Filma a una carpeta de cuadros (se puede reanudar si el navegador se cae) y luego codifica."""
    from playwright.sync_api import sync_playwright
    ac = Acabado(vineta=0.0, grano=2.0); N = int(round(DUR * FPS)); t0 = time.time()
    dc = os.path.join(AQUI, 'cuadros'); os.makedirs(dc, exist_ok=True)
    ruta = lambda n: os.path.join(dc, 'c_%05d.png' % n)
    caidas = 0
    while caidas < 60:
        pend = [n for n in range(N) if not os.path.exists(ruta(n))]
        if not pend: break
        try:
            with sync_playwright() as pw:
                b, pg = abre(pw, html)
                for n in pend:
                    im = cuadro(pg, ac, n); tmp = ruta(n) + '.tmp.png'
                    cv2.imwrite(tmp, im, [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(tmp, ruta(n))
                    if n % 30 == 0: print('cuadro %d de %d · %.0f s' % (n, N, time.time() - t0), flush=True)
                b.close()
        except Exception as e:
            caidas += 1; print('caída %d (%s); se reanuda' % (caidas, str(e).split('\n')[0][:90]), flush=True); time.sleep(4)
    assert not [n for n in range(N) if not os.path.exists(ruta(n))], 'faltan cuadros'
    tmp = salida[:-4] + '.tmp.mp4'
    rc = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(dc, 'c_%05d.png'), '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                         '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp]).returncode
    if rc == 0: os.replace(tmp, salida)
    print('filmado rc=%d en %.0f s · %d caídas' % (rc, time.time() - t0, caidas), flush=True)


if __name__ == '__main__':
    html = pagina()
    if sys.argv[1] == 'snap':
        ts = [float(x) for x in sys.argv[2].split(',')]
        r = snap(html, ts, os.path.join(AQUI, 'rev'))
        print(hoja(r, os.path.join(AQUI, 'rev_%s.jpg' % (sys.argv[3] if len(sys.argv) > 3 else 'a')), por_fila=int(os.environ.get('FILA', 6))))
    elif sys.argv[1] == 'portada':                                                                  # arranque en blanco y negro con el primer titular completo
        t = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
        im = cv2.imread(snap(html, [t], os.path.join(AQUI, 'rev'))[0]); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        print('croma del cuadro antes de pasarlo a gris:', int((im.max(axis=2).astype(int) - im.min(axis=2)).max()))
        cv2.imwrite(os.path.join(AQUI, 'portada 9x16.jpg'), g, [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(os.path.join(AQUI, 'portada 4x5.jpg'), g[285:1635], [cv2.IMWRITE_JPEG_QUALITY, 95])
    elif sys.argv[1] == 'film':
        final = os.path.join(AQUI, 'PUNTA DE LANZA - Cuanto tarda implementar Odoo - reel 9x16.mp4')
        filma(html, final)
        tmp = os.path.join(AQUI, 'x45.tmp.mp4'); f45 = os.path.join(AQUI, 'PUNTA DE LANZA - Cuanto tarda implementar Odoo - feed 4x5.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vf', 'crop=1080:1350:0:285', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f45); print('listo', final, flush=True)
